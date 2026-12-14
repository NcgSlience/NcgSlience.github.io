---
title: 工业自动化 · 板块概览
description: 把电气控制、PLC、供电、拖动、现场总线串成一条能用的线
---

# 工业自动化 · 板块概览

工业自动化这门手艺，学校里拆成六七门课讲：低压电器、PLC、供电、电力拖动、计算机控制、现场总线。考试是分开的，干活时却是一件事：**让一台设备按既定逻辑、稳定、安全地动起来**。

这一板块按"器件 → 控制 → 系统 → 集成"重排，尽量让每篇都能单独查，也能顺着读。

## 知识地图

```mermaid
flowchart TD
  d["器件与执行<br/>低压电器 / 接触器 / 熔断器 / 传感器"]
  p["电力与拖动<br/>供电 / 电机 / 变频器"]
  c["控制核心<br/>PLC / 计算机控制 / DSP·FPGA"]
  s["系统与集成<br/>SCADA / 现场总线 / 机器人"]
  d --> c
  p --> c
  c --> s
  classDef dev fill:#ecfeff,stroke:#0891b2,color:#164e63;
  classDef pow fill:#fff7ed,stroke:#ea580c,color:#7c2d12;
  classDef ctrl fill:#eef2ff,stroke:#4f46e5,color:#1e1b4b;
  classDef sys fill:#f5f3ff,stroke:#7c3aed,color:#4c1d95;
  class d dev;
  class p pow;
  class c ctrl;
  class s sys;
```

## 建议阅读顺序

| 顺序 | 内容 | 为什么先读它 | 对应课程 |
| --- | --- | --- | --- |
| 1 | [PLC 原理及应用](/industrial/plc) | 最常用、最容易上手，面试也爱问 | 电气控制与 PLC |
| 2 | [传感器与检测](/industrial/sensor) | 没有信号就没有控制 | 检测技术 |
| 3 | [供电技术](/industrial/power) | 选型、保护、安全都绕不开 | 供用电技术 |
| 4 | [电机与拖动](/industrial/motor) | 被控对象的脾气 | 电机学 / 拖动基础 |
| 5 | [电力拖动自动控制系统](/industrial/drive) | 从开环到闭环 | 运动控制系统 |
| 6 | [计算机控制技术](/industrial/computer-control) | 离散化、PID、采样 | 计算机控制 |
| 7 | [现场总线与工业以太网](/industrial/fieldbus) | 把设备连起来 | 工业通信 |
| 8 | [SCADA / HMI / 组态](/industrial/scada) | 把画面和数据做出来 | 组态技术 |
| 9 | [DSP](/industrial/dsp) / [FPGA/CPLD](/industrial/pld) | 需要算得快、时序硬的时候 | DSP / EDA |
| 10 | [项目案例](/industrial/project) | 把上面这些装进一个柜子 | 综合实训 |

## 三句话记住这个板块

1. **器件决定能不能安全地动**：接触器、断路器、熔断器、热继电器，选错一个就是事故。
2. **控制决定动不动得对**：PLC 扫描周期、梯形图、互锁、急停，是工业现场的"操作系统"。
3. **集成决定好不好用**：Modbus/Profinet/OPC UA 打通之后，才有 SCADA、MES 和"工业 4.0"。

## 这个板块会写什么

- 每篇都尽量给**参数、选型表、接线或报文示例**，而不是只抄定义
- 考试向的条目会标出"常考"，工作向的会标"现场经验"
- 旧站迁移过来的笔记会注明「原配图已失效」，并把图里的结论用文字补回来

> 说明：原站 PLC / 供电 / 拖动几篇里的示意图托管在第三方图床，图床已停止服务，图片无法恢复。正文结论已保留。
