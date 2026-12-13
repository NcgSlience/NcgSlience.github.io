---
title: 可编程逻辑器件（FPGA / CPLD）
description: LUT、时序约束、Verilog 写法与开发流程，从门电路到能跑的板子
---

# 可编程逻辑器件（FPGA / CPLD）

PLD 是把"电路"变成可编程的东西。单片机按顺序执行指令，FPGA 则是**把逻辑门连起来并行工作**，所以它能做到纳秒级响应、几十路并行。

典型场景：多轴脉冲控制、高速采样、图像预处理、通信协议硬核、原型验证。

## 家族与区别

| 器件 | 结构 | 容量 | 掉电 | 适合 |
| --- | --- | --- | --- | --- |
| PAL/GAL | 与或阵列 | 很小 | 保持 | 老式逻辑替换 |
| CPLD | 宏单元 + 互连 | 小 | 保持（Flash） |  glue logic、时序控制 |
| FPGA | LUT + 寄存器 + 布线 | 大 | 丢失（需配置） | 并行计算、协议、算法 |

FPGA 内部的关键资源：

- **LUT**：查找表，几输入的真值表，实现组合逻辑
- **FF/寄存器**：LUT 后面的触发器，实现时序逻辑
- **BRAM**：块 RAM，缓存数据
- **DSP Slice**：硬件乘加，做滤波、FFT
- **IOB**：可编程 IO，支持不同电平标准

## Verilog 的三个纪律

1. **时序逻辑用非阻塞赋值 `<=`，组合逻辑用阻塞赋值 `=`**。混用会仿真对、综合错。
2. **一个 always 块只驱动一个信号**，否则综合出多驱动。
3. **复位要明确**：同步复位还是异步复位，全工程统一。

```verilog
// 一个带使能的分频器
module clk_div #(parameter N = 50_000_000) (
    input  wire clk,
    input  wire rst_n,
    output reg  tick
);
    reg [25:0] cnt;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cnt  <= 0;
            tick <= 1'b0;
        end else if (cnt == N - 1) begin
            cnt  <= 0;
            tick <= 1'b1;
        end else begin
            cnt  <= cnt + 1'b1;
            tick <= 1'b0;
        end
    end
endmodule
```

跨时钟域的信号一定要打两拍（两级同步器），多 bit 数据用异步 FIFO 或握手，不能直接采样。

## 开发流程

```
设计输入(Verilog) → 功能仿真 → 综合(Synthesis) → 实现(布局布线)
→ 时序分析 → 生成比特流 → 下载/固化 → 板级调试
```

每一步都可能出问题，但 80% 的坑在前两步：

- 仿真不过，别急着上板
- 综合出锁存器（latch），通常是组合逻辑的 if 没写全
- 时序不收敛（setup violation），先看关键路径，再考虑流水线

时序约束（SDC）要写清楚时钟频率、输入输出延迟、跨时钟域。不写约束，工具只会"尽力而为"，跑起来随时可能出错。

## 和软件思维的不同

- **并行**：所有 always 块同时工作，不是顺序执行
- **面积换速度**：想快就多复制几份逻辑，资源会涨
- **时序是硬约束**：组合逻辑链太长，时钟频率就上不去
- **没有"运行时"**：所有行为在综合时就定死了

一个直观的例子：软件里 `for` 循环 100 次要 100 个周期；FPGA 里展开成 100 份逻辑，1 个周期出结果，但资源乘 100 倍。

## 典型应用

- **多轴运动控制**：几十路脉冲同时输出，抖动纳秒级
- **高速数据采集**：ADC 并行采样 + 实时滤波
- **机器视觉**：图像二值化、卷积、连通域
- **工业通信**：EtherCAT 从站、自定义协议

## 常见坑

- 组合逻辑里写 `always @(*)` 却漏了 else，综合出锁存器
- 时钟用普通 IO 引入，抖动大，应该走全局时钟网络
- 跨时钟域直接打拍，数据错位
- 复位释放不同步，上电瞬间状态乱
- 不做时序分析就上板，实验室能跑，现场温度一变就挂

## 两个能跑的小模块

### UART 发送

50MHz 时钟、115200 波特率，分频系数 $DIV=50\times10^6/115200=434$，每比特占 434 个时钟（8.68μs）。一帧 10 位：1 起始 + 8 数据（低位先发）+ 1 停止。

```verilog
module uart_tx #(
    parameter CLK_HZ = 50_000_000,
    parameter BAUD   = 115_200
)(
    input  wire       clk,
    input  wire       rst_n,
    input  wire       tx_start,
    input  wire [7:0] tx_data,
    output reg        tx,
    output reg        busy
);
    localparam integer DIV = CLK_HZ / BAUD;   // 434

    reg [15:0] cnt;
    reg [3:0]  bit_i;
    reg [9:0]  shifter;                        // {停止, 数据[7:0], 起始}

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            tx <= 1'b1; busy <= 1'b0; cnt <= 0; bit_i <= 0; shifter <= 10'h3FF;
        end else if (!busy) begin
            if (tx_start) begin
                shifter <= {1'b1, tx_data, 1'b0};
                busy    <= 1'b1;
                cnt     <= 0;
                bit_i   <= 0;
                tx      <= 1'b0;               // 起始位先拉低
            end
        end else if (cnt == DIV - 1) begin
            cnt <= 0;
            if (bit_i == 4'd9) begin
                busy <= 1'b0;
                tx   <= 1'b1;                  // 停止位结束，回空闲高
            end else begin
                bit_i   <= bit_i + 1'b1;
                shifter <= {1'b1, shifter[9:1]};   // 右移，低位先出
                tx      <= shifter[1];
            end
        end else begin
            cnt <= cnt + 1'b1;
        end
    end
endmodule
```

注意 `DIV` 是整数除，50MHz 下误差 0.008%，可以忽略；换 25MHz 时钟时这行会自动跟着变。实际还常加一个 16 字节的发送 FIFO——两个字节连着来时如果不管 `busy`，上一帧会被直接冲掉，串口助手上看到的就是乱码。

### 按键消抖

机械按键抖动 5~20ms，取 10ms 稳定判定。50MHz 下计数 500000 次，需要 19 位以上，用 20 位寄存器。

```verilog
module debounce #(parameter CNT_MAX = 500_000) (
    input  wire clk,
    input  wire rst_n,
    input  wire key_in,
    output reg  key_out
);
    reg [1:0]  sync;            // 两级同步，防亚稳态
    reg [19:0] cnt;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            sync <= 2'b11; cnt <= 0; key_out <= 1'b0;
        end else begin
            sync <= {sync[0], key_in};
            if (sync[1] != key_out) begin
                if (cnt == CNT_MAX - 1) begin
                    cnt <= 0; key_out <= sync[1];   // 稳定 10ms 才认
                end else cnt <= cnt + 1'b1;
            end else begin
                cnt <= 0;                           // 抖回去就清零重来
            end
        end
    end
endmodule
```

两级同步器是必须的：`key_in` 是异步信号，直接进状态机迟早出亚稳态。

## 时序约束怎么写

Vivado 里一段最小可用的 SDC：

```tcl
create_clock -name clk_50m -period 20.000 [get_ports clk]
derive_pll_clocks
derive_clock_uncertainty

set_input_delay  -clock clk_50m -max 6.0 [get_ports uart_rx]
set_input_delay  -clock clk_50m -min 1.0 [get_ports uart_rx]
set_output_delay -clock clk_50m -max 4.0 [get_ports {pwm_out[*]}]
set_false_path   -from [get_ports key_in]
```

`create_clock -period 20.000` 就是声明一个 50MHz 的时钟源。`set_input_delay` 描述外部器件的行为：相对于时钟沿，数据最多晚 6ns 稳定（约束 setup），最早 1ns 就变（约束 hold）。这两个数来自外部器件的 Tco 和板上走线延迟，不写的话工具按 0 处理，实际板子跑起来就随机出错。`set_output_delay` 同理，描述下游芯片对数据的建立/保持要求。

`set_false_path` 用于确实不需要时序检查的路径——比如按键这种慢速异步输入，但它**不能替代两级同步器**，只是不让工具白费力气。约束写完必须看时序报告：WNS 为正是底线，留 10%~20% 余量更稳。50MHz 的设计 WNS 通常有 3~8ns，若只剩 0.2ns，说明组合逻辑链太长，该插寄存器了。

## FPGA 与 MCU 怎么选

| 维度 | MCU / DSP | FPGA |
| --- | --- | --- |
| 响应延迟 | μs 级，看中断嵌套 | 2~20ns，几个时钟 |
| 抖动 | 中断延迟有不确定量 | 确定性，<1 个时钟 |
| 并行度 | 顺序执行，靠分时 | 真并行，几十路互不影响 |
| 单位成本 | 几十元 | 几十到几百元 |
| 开发周期 | 短，C 生态成熟 | 长，2~4 倍工作量 |
| 适合 | 逻辑控制、通信、HMI | 多轴脉冲、高速采样、图像 |

判断标准可以简化成两句话：任务不超过两个、延迟要求宽于 10μs，用 MCU；要 8 路以上同步脉冲，或延迟必须压到 1μs 以内，用 FPGA。两样都占的场合就分工——FPGA 管脉冲和采样，MCU 跑界面和通信，中间用 SPI 或双口 RAM 交换数据。

成本要按整板算：一块入门 FPGA 板 200 元上下，同档 DSP 开发板 80 元；但 8 路脉冲发生、4 路编码器计数这些外设，DSP 侧往往还要加扩展芯片，差价经常被抵消掉。真正拉开差距的是开发周期。

现场经验：不要拿 FPGA 做"带界面的主控"。菜单、参数存储、Modbus 握手这些用 C 写一晚上就好，用 Verilog 写状态机要一周，还容易漏分支。让 FPGA 只干它擅长的高速并行部分。

## 速记

- FPGA = LUT + 寄存器 + 布线，靠配置而不是指令
- 时序逻辑 `<=`，组合逻辑 `=`，一个 always 一个信号
- 跨时钟域：两级同步或异步 FIFO
- 综合出 latch，先查 if 是否写全
- 不写时序约束，等于没做设计
