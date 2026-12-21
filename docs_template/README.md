# 文档模板说明

## 目录结构

本目录提供项目知识库的结构示例。安装器不复制该目录。调用 harness-setup 时根据项目实际情况补充 docs/，保留已有知识与定制规则。

## 各目录用途

| 目录 | 用途 |
|------|------|
| `architecture/` | 架构知识、隐性约定 |
| `product/` | 产品规则、接口规范 |
| `standards/` | 测试规范、SQL 规范 |
| `specs/` | 系统技术规格参考 |

## OpenSpec 目录说明

`openspec/` 目录**不在**此模板中，它由 setup 动态创建：

```
openspec/
├─ changes/
│  ├─ <change-id>/        ← 每次 /harness-propose 时创建
│  └─ archive/            ← 每次 /harness-archive 时归档
└─ specs/
   └─ index.md
```

**原因**：openspec 是工作目录，内容随项目演进，不适合作为静态模板。
