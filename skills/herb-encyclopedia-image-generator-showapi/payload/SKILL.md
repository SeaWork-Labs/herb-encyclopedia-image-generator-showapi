---
name: herb-encyclopedia-image-generator-showapi
description: 基于上传的中药材图片进行多模态视觉识别，自动识别最可能的中药植物名称与外观特征，融合用户指定视觉风格（默认莫兰迪扁平插画）智能组装含名称、原型、干燥药材及免责声明的科普图提示词，并生成标准化中药科普插画；适用于中医药科普教育、生活健康服务、图片创作、中药材学习鉴别场景
dependency:
  python: []
---

# 中药大全-基于图片识别生成科普图文

## 任务目标
- 上传一张中药材/植物照片，自动识别其主体最有可能的中药植物名称与外观特征
- 结合用户指定或默认的视觉风格词，智能组装包含名称、原型植物、干燥药材形态及免责声明的科普图提示词
- 调用生图引擎输出标准化、可直接用于传播的中药科普插画图片
- 触发场景：中医药科普教育（education）、生活健康服务（life_service）、图片创作（image_creation）

## 能力组成

### 能力流程描述
该技能以用户上传的中药材图片（photo_image）为核心输入，配合可选的风格提示词（prompt）与图像宽高比（aspect_ratio），整体执行链路如下：

1. **合规校验优化**：对用户输入的图片与提示词进行合规性校验与优化，保障内容安全合规；
2. **中药材视觉识别**：调用多模态大模型识别上传图片主体最有可能的中药植物，提取其名称与外观特征；
3. **组装生图提示词**：将识别出的中药名称与用户输入的风格提示词（未传或未识别到时默认「莫兰迪扁平插画」）融合，组装包含名称、原型、干燥药材及免责声明的完整科普图提示词；
4. **执行生图任务**：将最终提示词与用户指定的宽高比提交至生图引擎，发起图片生成任务；
5. **轮询生图结果**：系统内部自动轮询生图任务状态（间隔 5 秒，超时 1200 秒），直至任务成功（task_status === 'SUCCEEDED'），输出最终科普图。

数据流转方式：`photo_image + prompt + aspect_ratio` → 合规校验 → 视觉识别（中药名称/外观特征）→ 提示词组装（识别结果 + 用户风格融合）→ 生图任务（final_prompt + aspect_ratio）→ 内部轮询 → 输出 `generated_image_url + final_prompt`。

### 技能能力组成流程图

![技能能力组成流程图](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a912a243c51f24167024990/snapshot/flow_chart/2c5c01ae19.jpg?t=1787899999)

```mermaid
flowchart TD
    A["用户输入<br/>photo_image 中药材图片(必填)<br/>prompt 风格提示词(选填)<br/>aspect_ratio 宽高比(选填)"] --> B["合规校验优化"]
    B --> C["中药材视觉识别<br/>识别主体最可能的中药植物<br/>提取名称与外观特征"]
    C --> D["组装生图提示词<br/>识别结果 + 用户风格融合"]
    D --> E["执行生图任务<br/>final_prompt + aspect_ratio"]
    E --> F["轮询生图结果<br/>间隔5s / 超时1200s"]
    F -->|"task_status === 'SUCCEEDED'"| G["技能输出<br/>generated_image_url 中药科普图URL<br/>final_prompt 最终生图提示词"]
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包
- 计费说明：单次调用预估费用 0.22 元，实际计费按输出内容消耗 token 多少有所浮动

## 入参说明
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| photo_image | base64/string | 是 | - | 中药材图片，支持传入标准 Base64 编码字符串或普通 URL |
| aspect_ratio | string | 否 | 1:1 | 图像宽高比；可选值：1:1、3:4、4:3、16:9、9:16 |
| prompt | string | 否 | 莫兰迪扁平插画 | 提示词，可填写猜测的中药，也可填入构图视觉风格（可选：莫兰迪扁平插画、清新水彩手绘、商务极简线框、复古粉笔板书）。未传或未识别到时默认使用「莫兰迪扁平插画」 |

## 出参说明
| 字段名 | 类型 | 说明 |
| --- | --- | --- |
| final_prompt | string | 融合了视觉识别结果和用户指定风格后的完整生图提示词 |
| generated_image_url | string(url) | 生成的中药科普图片访问地址 |

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a912a243c51f24167024990"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现图片内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   收集中药材图片（标准 Base64 编码字符串或普通 URL，必填），确认图像宽高比（选填，默认 1:1）与提示词/视觉风格（选填，默认莫兰迪扁平插画）。

2. **异步提交生成任务**
   调用脚本异步执行中药材视觉识别与科普图生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例（图片 URL 方式）：
   ```bash
   python scripts/execute_task.py --image "https://oss.showapi.com/doc/4888/168/5961598fb64d_1787900535476.jpg?x-oss-process=image/resize,p_100" --prompt "莫兰迪扁平插画" --aspect-ratio "1:1" --async
   ```
   本地图片方式（自动转 Base64）：
   ```bash
   python scripts/execute_task.py --image-file "/path/to/herb.jpg" --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```
4. 等待结果完成
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取 `generated_image_url`（中药科普图）与 `final_prompt`（最终生图提示词），可用于科普内容发布、教学课件配图、健康自媒体传播等场景。

6. 生成html页面
   生成一个简单的html页面来融合返回的主要信息，特别是图片。

## 使用示例
### 示例1：中药材科普插画生成
- 输入：上传一张干燥枸杞（或其原植物）照片，生成莫兰迪扁平插画风格科普图
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：识别出的中药名称与外观特征 + 标准化中药科普插画 + 最终生图提示词
- 配置要点：photo_image 必传；prompt 与 aspect_ratio 可不传，默认「莫兰迪扁平插画」+ 1:1

### 示例2：教学课件配图制作
- 输入：为中医药课堂制作清新水彩手绘风格的药材科普配图
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：含名称、原型、干燥药材及免责声明的课件科普插画
- 配置要点：prompt 填「清新水彩手绘」，aspect_ratio 建议 4:3 适配课件版式

### 示例3：健康自媒体竖版配图
- 输入：为健康类图文/短视频制作竖版药材科普图
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：适配手机端浏览的竖版中药科普插画
- 配置要点：aspect_ratio 选 9:16；prompt 可填写猜测的中药名称辅助识别

## 生成效果示例
### 描述
技能实际运行后输出两个核心字段：
- `final_prompt`：融合了视觉识别结果和用户指定风格后的完整生图提示词，其中包含识别出的中药名称、原植物外观特征、干燥药材形态描述以及「仅供科普参考」的免责声明；
- `generated_image_url`：生成的标准化中药科普插画图片访问地址，画面采用用户指定（或默认莫兰迪扁平插画）的统一视觉风格，构图简洁、色调柔和，可直接用于科普文章配图、教学课件、健康自媒体内容等场景。

可视化呈现方式：可直接以 HTML 页面展示生成的科普图与提示词说明，图片支持在线访问与下载。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![中药科普图生成效果1](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a912a243c51f24167024990/snapshot/caseImgs/f6637d496f.png?t=1787899948)

![中药科普图生成效果2](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a912a243c51f24167024990/snapshot/caseImgs/984a738de5.png?t=1787899950)

![中药科普图生成效果3](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a912a243c51f24167024990/snapshot/caseImgs/f346b7e360.png?t=1787899950)

![中药科普图生成效果4](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a912a243c51f24167024990/snapshot/caseImgs/adc832a9cb.png?t=1787899951)

接口返回 JSON 实际形态示例：
```json
{
  "showapi_res_body": {
    "final_prompt": "莫兰迪扁平插画风格的中药科普图：主体为识别出的中药材「枸杞」，包含原植物宁夏枸杞的外观特征描述、干燥药材形态（类纺锤形、表面皱缩、红色至暗红色果实）图示，以及「本图仅供科普参考，不构成医疗建议」的免责声明；构图简洁、低饱和度配色、扁平化视觉表达",
    "generated_image_url": "https://oss.showapi.com/workflow/xxx/generated/herb_science_image.png"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交中药材识别与科普图生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "final_prompt": "融合了视觉识别结果和用户指定风格后的完整生图提示词",
    "generated_image_url": "生成的中药科普图片访问地址"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. photo_image 为必填项，需传入标准 Base64 编码字符串或可访问的图片 URL，图片主体应为中药材或其原植物，识别准确度受图片清晰度影响。
2. 所有任务**强制异步执行**，提交任务时请使用 `--async` 参数，提交后仅返回唯一 task_id。
3. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
4. 视觉识别结果为 AI 推测的最可能中药，未必完全准确；生成的科普图仅供科普参考，不构成医疗建议。
5. prompt 未传或未识别到风格词时，默认使用「莫兰迪扁平插画」；可选视觉风格：莫兰迪扁平插画、清新水彩手绘、商务极简线框、复古粉笔板书。
6. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。