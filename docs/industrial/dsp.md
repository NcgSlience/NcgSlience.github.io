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

## 速记

- 哈佛结构 + 流水线 + 硬件乘加 = DSP 的三件套
- C2000 的外设组合就是为电机控制设计的
- 电流环放 PWM 中断，主循环做慢任务
- Q15 乘法后要右移，注意饱和
- PWM 触发 ADC，是采到干净电流的前提
