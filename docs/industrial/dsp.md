---
title: DSP 原理及应用
description: 哈佛结构、流水线、PWM/ADC 外设，以及电机控制里的定点运算
---

# DSP 原理及应用

DSP（Digital Signal Processor）不是"会算数的单片机"。它的设计目标是**每个时钟周期都能完成一次乘加**，所以结构、指令、外设都为实时信号处理让路。

典型场景：电机矢量控制、数字电源、音频处理、振动分析。

## 和通用 MCU 的区别

| 维度 | 通用 MCU | DSP |
| --- | --- | --- |
| 总线 | 冯·诺依曼（程序与数据共用） | 哈佛结构（程序、数据分开） |
| 乘加 | 需要多个周期 | 单周期 MAC，硬件乘法器 |
| 寻址 | 常规 | 循环寻址、位反序寻址 |
| 外设 | 通用 | 高精度 PWM、高速 ADC、捕获单元 |
| 典型主频 | 几十 MHz | 100~300 MHz |

哈佛结构让取指令和取数据同时进行，配合流水线，才能做到"一个周期一条乘加"。

## 以 TMS320F28335 为例

TI C2000 系列里最常见的一颗：

- 主频 150MHz，单周期 32 位乘加
- 浮点单元（FPU），省掉定点定标的痛苦
- 18 路 12 位 ADC，80ns 转换
- 18 路 PWM，支持死区、互补输出
- 6 路 eCAP 捕获，适合测转速/测频
- eQEP 正交编码器接口，直接接增量编码器

这套外设组合就是为电机控制准备的：PWM 驱动、ADC 采电流、eQEP 读转速、eCAP 测位置。

## 定点与浮点

定点 DSP 用 Q 格式表示小数：

$$x_{Q15} = \text{round}(x \times 2^{15})$$

范围 $[-1, 1)$，精度 $2^{-15}$。两个 Q15 相乘得到 Q30，要右移 15 位回到 Q15，并注意溢出饱和。

浮点 DSP 写起来简单，但**运算结果一致性和中断延迟**要自己保证。做电机控制时，电流环通常放在 PWM 中断里，中断里不要做浮点除法、不要打印。

## 开发流程（CCS）

1. 新建工程，选芯片型号，配置时钟与引脚（SysConfig 或手动）
2. 初始化：PLL、GPIO、ePWM、ADC、中断
3. 主循环做慢任务（通信、状态机），中断做快任务（电流环、保护）
4. 用 Graph / Expressions 观察波形，用 CPU Timer 测中断耗时
5. 烧写到 Flash，配置引导模式

中断服务函数里只做三件事：**采样、计算、更新占空比**。其他全扔到主循环。

## 一个电流环的骨架

```c
__interrupt void epwm1_isr(void)
{
    float ia = ADC_readPhaseA();          // 读 ADC 结果
    float ib = ADC_readPhaseB();
    float ic = -(ia + ib);                // 三相和为零

    // Clarke + Park
    float ialpha = ia;
    float ibeta  = (ia + 2.0f * ib) * 0.57735027f;
    float id =  ialpha * cos_th + ibeta * sin_th;
    float iq = -ialpha * sin_th + ibeta * cos_th;

    // 两个 PI
    float ud = pi_calc(&pi_d, id_ref - id);
    float uq = pi_calc(&pi_q, iq_ref - iq);

    // 反 Park + SVPWM
    svpwm(ualpha, ubeta);

    EPwm1Regs.ETCLR.bit.INT = 1;          // 清中断
    PieCtrlRegs.PIEACK.all = PIEACK_GROUP3;
}
```

这段的重点不是公式，而是**中断里没有阻塞、没有动态内存、没有浮点异常**。

## 常见坑

- ADC 采样时刻和 PWM 不同步，采到开关噪声，电流波形全是毛刺 → 用 PWM 触发 ADC
- 中断里调用 `printf`，实时性直接崩
- Q 格式乘法忘记移位，数值越算越小
- 死区时间设太小，上下管直通，炸管
- Flash 里跑高速中断，没把关键代码搬到 RAM，延迟不稳定

## 中断与 ADC 采样时序

F28335 主频 150MHz，功率级开关频率 10kHz，PWM 用增减计数：$T_s=100\mu s$，周期寄存器

$$TBPRD=\frac{150\times10^6}{2\times10\times10^3}=7500$$

触发链是纯硬件的一条线，软件不参与：

```
计数器到 0 → EPWMxSOCA 触发 → ADC 采样保持 → 转换完成 EOC
→ ADCINT 置位 → PIE 应答 → CPU 进入 epwm1_isr
```

关键是采样点落在**下管导通的中点**，离上下管的开关沿越远越好。增减计数时把 SOCA 设在计数器等于 0 的时刻，或者设在下溢后 $TBPRD/20$ 处，避开死区和振铃。ADC 时钟由 PLL 分频得到（25MHz，40ns/周期），采样保持窗口 `ACQ_PS` 给 15 个 ADCCLK，即 600ns，让采样电容充到位。

触发源还有个坑：SOCA 只能放在一种计数方向，增减计数时若上下溢都触发，一个 PWM 周期会采两次，结果寄存器被后一次覆盖，控制环拿到的是上一拍的旧值。多路 PWM 要同步时，用 EPWM1 当主机、其余从 SYNCIN 跟随，保证所有通道在同一时刻采样，否则三相电流不是同一时刻的值，Park 变换出来的 $i_d$、$i_q$ 会带工频纹波。

中断服务流程固定成四步：读结果寄存器（12 位左对齐，右移 4 位）、标幺化、算控制量、写 CMPA。耗时预算：

| 环节 | 耗时 | 说明 |
| --- | --- | --- |
| 触发到 ADC 启动 | <0.1 μs | 硬件触发 |
| 3 通道采样 + 转换 | 1.5~2 μs | 每通道 600ns + 80ns 转换 |
| 中断响应与现场保护 | 0.3~0.5 μs | 含 PIE 应答 |
| Clarke/Park + 2 个 PI | 1.0~1.5 μs | FPU 约 200 周期 |
| 反 Park + SVPWM | 1.5~2 μs | 算 6 路比较值 |
| 合计 | 4~6 μs | 占 100 μs 的 5% 左右 |

超过 30% 就要查了：多半是中断里塞了浮点除法、查表或串口打印。

## 定点 PID 实现

Q15 里 1.0 记作 32767，Q15×Q15 得 Q30，要右移 15 位回到 Q15。增量式最适合定点：累加量用 `int32_t` 存 Q15，相当于把量程扩大 65536 倍，不容易溢出。

```c
#define K_Q15(x) ((int16_t)((x) * 32768.0f))

typedef struct {
    int16_t kp, ki, kd;   /* 全部 Q15 */
    int32_t integ;        /* Q15 累加器，用 32 位扩位 */
    int16_t e1, e2, out_max;
} pid_q15_t;

static inline int16_t sat16(int32_t v)
{
    if (v >  32767) return  32767;   /* 正饱和 */
    if (v < -32768) return -32768;   /* 负饱和 */
    return (int16_t)v;
}

int16_t pid_calc(pid_q15_t *p, int16_t err)
{
    int32_t du  = ((int32_t)p->kp * (err - p->e1)) >> 15;          /* P */
    du += ((int32_t)p->ki * err) >> 15;                            /* I */
    du += ((int32_t)p->kd * (err - 2 * p->e1 + p->e2)) >> 15;      /* D */

    p->integ += du;                                                /* 增量累加成位置 */
    if (p->integ >  ((int32_t)p->out_max << 15)) p->integ =  ((int32_t)p->out_max << 15);
    if (p->integ < -((int32_t)p->out_max << 15)) p->integ = -((int32_t)p->out_max << 15);

    p->e2 = p->e1;
    p->e1 = err;
    return sat16(p->integ >> 15);
}
```

算一笔：电流标幺化后额定 10A 对应 32767，实测 8A 约等于 26214；$K_p=0.6$ 存成 19661。若一个周期内误差增加了 1000（约满量程 3%），比例增量 $=19661\times1000\gg15=600$，占满量程 1.8%。这个量级说明 $K_p=0.6$ 不算激进。

两个细节：算术右移对负数是向下取整，误差 1 个 LSB，控制环不在乎；但**累加限幅必须做**，否则积分器溢出回绕，输出会瞬间跳到反方向。

## CCS 调试技巧

**Graph 看波形**：Tools → Graph → Single Time，起始地址填全局数组名，Buffer Size 给 1024，勾上 Continuous Refresh。变量必须是全局的，局部变量出了作用域就被覆盖；被编译器优化掉的变量，Graph 上就是一条直线，要加 `volatile` 或者设 `-O0` 再看。板子在实时运行时用 Silicon Real-time Mode，暂停刷新就不会打断控制环。

**CPU Timer 测耗时**：在 ISR 入口读 `CpuTimer0Regs.TIM.all`，出口再读一次，差值乘以 $1/150MHz=6.67ns$ 就是耗时。定时器是递减的，所以用入口减出口。更可信的办法是拉一个空闲 GPIO，用示波器量高电平宽度，不受优化和缓存影响。

**Flash 搬到 RAM**：150MHz 下 Flash 要插 5 个等待周期，取指不连续，中断延迟会抖。做法是给函数加 `#pragma CODE_SECTION(fn, "ramfuncs")`，在 .cmd 里把 `ramfuncs` 段 load 到 Flash、run 到 RAM，启动时 `memcpy(&RamfuncsRunStart, &RamfuncsLoadStart, &RamfuncsLoadEnd - &RamfuncsLoadStart)`，再调 `InitFlash()`。电流环、保护中断这些函数都值得搬。

现场经验：别在中断里用 `printf` 或断点。实在要观察，让中断只把数据写进环形缓冲，主循环慢慢往外送——一次 `printf` 的几毫秒，足够让 PWM 丢十几个周期。

## 速记

- 哈佛结构 + 流水线 + 硬件乘加 = DSP 的三件套
- C2000 的外设组合就是为电机控制设计的
- 电流环放 PWM 中断，主循环做慢任务
- Q15 乘法后要右移，注意饱和
- PWM 触发 ADC，是采到干净电流的前提
