---
title: 工业 4.0 总览
description: 从 CPS、九大支柱到 ISA-95 分层与落地路径，讲清工业 4.0 到底是什么
---

# 工业 4.0 总览

工业 4.0（Industry 4.0）不是某一台设备、某一套软件，而是把**物理设备、数据、软件和人**连成一张可优化、可追溯的网络。德国在 2011 年汉诺威工博会上提出这个概念，核心是 **CPS（Cyber-Physical Systems，信息物理系统）**：物理世界与数字世界实时映射、互相控制。

## 四次工业革命，先定位

| 阶段 | 标志 | 能力 |
| --- | --- | --- |
| 1.0 | 蒸汽机、机械化 | 用机器替代体力 |
| 2.0 | 电力、流水线 | 大规模批量生产 |
| 3.0 | PLC、计算机、自动化 | 程序化控制 |
| 4.0 | CPS、物联网、AI | 数据驱动、柔性、可预测 |

很多工厂卡在 2.0~3.0：有 PLC、有 SCADA，但数据留在设备里、靠 Excel 汇总。工业 4.0 的第一步不是买新设备，而是**把现有设备的数据取出来**。

![工业 4.0 九大支柱](/figures/industry40-pillars.svg)

*图：九大支柱技术。它们不是九个独立项目，而是围绕"数据"互相配合。*

## 分层看：ISA-95 五层

![ISA-95 分层](/figures/industry40-isa95.svg)

*图：从 L0 现场层到 L4 企业层。工业 4.0 的价值在于跨层打通：现场数据向上，排产/配方/参数向下。*

| 层 | 典型系统 | 作用 | 本站相关 |
| --- | --- | --- | --- |
| L4 | ERP | 订单、库存、成本 | — |
| L3 | MES / APS / WMS / QMS | 排产、执行、追溯、质量 | 下文 |
| L2 | SCADA / HMI / 历史库 | 监视、报警、趋势 | [SCADA](/industrial/scada) |
| L1 | PLC / DCS / 运动控制 | 实时控制 | [PLC](/industrial/plc)、[拖动](/industrial/drive) |
| L0 | 传感器、执行器、仪表 | 采集与动作 | [传感器](/industrial/sensor) |

层与层之间靠协议和接口相连：L0-L2 用现场总线/工业以太网，L2-L3 用 OPC UA、数据库或 MQTT，L3-L4 用接口/数据中台。详见 [现场总线与工业以太网](/industrial/fieldbus) 和 [IIoT 与边缘数据](/industrial/iiot)。

## 工业 4.0 的设计原则

1. **互操作性**：不同厂商的设备、软件能互相通信（OPC UA、MQTT 是基础）
2. **虚拟化**：用模型/数字孪生反映物理世界（[数字孪生](/industrial/digital-twin)）
3. **去中心化**：现场设备自己做局部决策，不必事事上报云端
4. **实时性**：关键控制与安全在本地毫秒级完成
5. **服务导向**：把设备能力封装成可复用的服务
6. **模块化**：产线可像积木一样快速重组

## MES 与 OEE：最常被问的两个词

**MES（Manufacturing Execution System）** 负责把订单变成车间动作：工单下发、物料跟踪、防错、质量记录、设备状态、追溯。它向上接 ERP，向下接 PLC/SCADA。它**不是** ERP 的替代，也不是"把报表搬到网页上"。

**OEE（Overall Equipment Effectiveness，设备综合效率）** 是衡量设备"真正有效"的指标：

$$\text{OEE} = \text{可用率} \times \text{性能} \times \text{良品率}$$

算例：计划运行 480min，停机 48min → 可用率 0.90；理论节拍 60 件/h、实际 57 件/h → 性能 0.95；良品率 0.98。则 $\text{OEE}=0.90\times0.95\times0.98\approx83.8\%$。世界级水平通常在 85% 以上，但不同行业差异很大，先看自己的基线。

## 落地路径（别一上来做整厂）

| 阶段 | 做什么 | 产出 |
| --- | --- | --- |
| 评估 | 盘设备、盘数据、定痛点 | 现状清单、指标基线 |
| 数据层 | 关键设备联网、协议转换、统一时间戳 | 可用的历史数据 |
| 单点应用 | OEE 看板 / 故障预警 / 能耗监控 | 一个能算清收益的场景 |
| 试点线 | 一条线打通 L0-L3 | 可复制的模板 |
| 扩展 | 推广到车间/多厂 | 标准化与治理 |

## 常见误区

- 先买大屏，再补数据：大屏只是结果，数据不干净就是摆设
- 把"MES"当成"各种报表的集合"：没有工单、物料、追溯的执行闭环，不叫 MES
- 追求 100% 自动化：工业 4.0 的目标是**柔性**，人机协作往往更划算
- 忽略 OT 安全：连网之后，攻击面从办公网延伸到产线
- 只做技术不做组织：流程、职责和培训不跟上，系统上线即闲置

## 延伸看图（Wikimedia Commons）

- [File:Industry 4.0 (cs).png](https://commons.wikimedia.org/wiki/File:Industry_4.0_(cs).png)（工业 4.0 概念示意图）
- [Category:Automated guided vehicles](https://commons.wikimedia.org/wiki/Category:Automated_guided_vehicles)（AGV 实拍）
- [File:Automation of foundry with robot.jpg](https://commons.wikimedia.org/wiki/File:Automation_of_foundry_with_robot.jpg)（铸造自动化机械臂）

> 继续读：[IIoT 与边缘数据](/industrial/iiot)、[数字孪生与虚拟调试](/industrial/digital-twin)、[SCADA 组态](/industrial/scada)。
