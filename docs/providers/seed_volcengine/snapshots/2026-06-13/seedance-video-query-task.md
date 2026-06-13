# Seedance Video Generation API — Query Task

Source: https://www.volcengine.com/docs/82379/1521309 (copied verbatim on 2026-06-13)

## Endpoint

```
GET https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks/{id}
```

Query the status of a video generation task.

**Note**: only tasks within the last 7 days can be queried, time range is
[T-7d, T) where T is the current UTC timestamp (seconds). Video URLs are valid
for 24 hours; download or save promptly.

## Authentication

API Key authentication. See [authentication docs](https://www.volcengine.com/docs/82379/1298459).

---

## Request Parameters

### Query String Parameters

#### id `string` (required, path parameter)

The video generation task ID to query.

---

## Response Parameters

#### id `string`

Video generation task ID.

#### model `string`

Model name and version used for the task, format: `model_name-version`.

#### status `string`

Task status:

- `queued`: queued
- `running`: task running
- `cancelled`: task cancelled (auto-deleted after 24h; only queued tasks can
  be cancelled)
- `succeeded`: task succeeded
- `failed`: task failed
- `expired`: task timed out

#### error `object | null`

Error information. Returns `null` on success, error object on failure.

Properties:
- `error.code` `string`: error code
- `error.message` `string`: error message

#### created_at `integer`

Task creation time as Unix timestamp (seconds).

#### updated_at `integer`

Current status update time as Unix timestamp (seconds).

#### content `object`

Video generation task output content.

Properties:
- `content.video_url` `string`: generated video URL (mp4 format). Valid for
  24 hours. Download or save promptly. Recommend configuring TOS data
  subscription for automatic backup.
- `content.last_frame_url` `string`: last frame image URL. Valid for 24 hours.
  Only returned when `return_last_frame: true` was set in the create task
  request. Format: png, same dimensions as video, no watermark.

#### seed `integer`

Seed value used for this request.

#### resolution `string`

Resolution of the generated video.

#### ratio `string`

Aspect ratio of the generated video.

#### duration `integer`

Duration of the generated video in seconds. Only one of `duration` or `frames`
is returned. `duration` is returned when `frames` was not specified in the
create task request.

#### frames `integer`

Frame count of the generated video. Only one of `duration` or `frames` is
returned. `frames` is returned when `frames` was specified in the create task
request.

#### framespersecond `integer`

Frame rate of the generated video.

#### generate_audio `boolean`

Whether the generated video includes synchronized audio. Only returned for
Seedance 2.0 & 2.0 fast, Seedance 1.5 pro.

- `true`: video includes synchronized audio
- `false`: video is silent

#### tools `array of objects` (NEW)

Tools actually used by the model for this request. Not returned if no tools
were used.

Properties:
- `tools.type` `string`: actual tool type used (`web_search`)

#### safety_identifier `string` (NEW)

End-user unique identifier. Returned as-is if set in the create task request.

#### priority `integer` (NEW)

Execution priority of the current request.

#### draft `boolean`

Whether the generated video is a Draft video. Only returned for Seedance 1.5
pro.

- `true`: current output is a Draft video
- `false`: current output is a normal video

#### draft_task_id `string`

Draft video task ID. Returned when generating a final video based on a Draft
video.

#### service_tier `string`

Service level used to process the task.

#### execution_expires_after `integer`

Task timeout threshold in seconds.

#### usage `object`

Token usage for this request.

Properties:
- `usage.completion_tokens` `integer`: tokens consumed by model for video
  generation. Can be used for billing reconciliation. Note: Seedance 2.0 series
  has minimum token usage; if actual usage < minimum, this field returns the
  minimum and billing is based on minimum.
- `usage.total_tokens` `integer`: total tokens consumed. Video generation models
  do not count input tokens (input = 0), so `total_tokens = completion_tokens`.
- `usage.tool_usage.web_search` `integer` (NEW): actual number of web search
  tool calls. Only returned when web search is enabled.
