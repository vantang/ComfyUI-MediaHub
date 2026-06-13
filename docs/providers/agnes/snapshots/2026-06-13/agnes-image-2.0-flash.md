# Agnes-Image-2.0-Flash Integration Guide


## 1. Model Introduction


**Agnes-Image-2.0-Flash** is a high-performance image generation and image editing model developed by **Sapiens AI**.


The model supports **text-to-image**, **image-to-image**, and **multi-image composition** workflows. It is suitable for fast creative production, image enhancement, marketing visual design, e-commerce product images, social content generation, and professional visual content creation.


Agnes-Image-2.0-Flash has been listed on the **Artificial Analysis Image Editing Leaderboard**, achieving an **ELO score of 1,184** [dynamically adjusted] and entering the **Top 20** range, demonstrating strong image editing capability among mainstream image models.


---


## 2. Model Overview


Agnes-Image-2.0-Flash is optimized for fast and high-quality image generation and image editing tasks.


The model supports the following capabilities:


| Capability            | Description                                                                 |
| --------------------- | --------------------------------------------------------------------------- |
| Text-to-Image         | Generate images from text prompts                                           |
| Image-to-Image        | Edit, transform, or enhance existing images                                 |
| Multi-Image Input     | Combine multiple reference images into a new image                          |
| Image Editing         | Modify composition, style, objects, backgrounds, scenes, and visual details |
| Style Control         | Adjust artistic style, lighting, layout, and visual direction               |
| Fast Generation       | Optimized for fast and cost-efficient production workflows                  |
| OpenAI-Compatible API | Uses a request structure compatible with the OpenAI Images API              |


---


## 3. Use Cases


| Scenario              | Example Use Cases                                                                  |
| --------------------- | ---------------------------------------------------------------------------------- |
| Creative Design       | Posters, concept art, social media visuals                                         |
| Marketing Content     | Product ads, campaign creatives, banners                                           |
| Text-to-Image         | Generate product images, illustrations, scene images, and concept art from prompts |
| Image Editing         | Object replacement, background changes, style transfer, partial image editing      |
| Character Composition | Combine multiple characters or reference images into the same scene                |
| Visual Production     | Generate assets for apps, websites, games, and videos                              |
| E-commerce            | Product image enhancement, contextual product scenes, marketing hero images        |
| Social Content        | Memes, avatars, thumbnails, lifestyle visuals                                      |


---


## 4. API Information


### Base URL


```plain text
https://apihub.agnes-ai.com
```


### Endpoint


```plain text
POST https://apihub.agnes-ai.com/v1/images/generations
```


### Headers


```bash
-H "Authorization: Bearer YOUR_API_KEY"
-H "Content-Type: application/json"
```


---


## 5. Model Name


```plain text
agnes-image-2.0-flash
```


| Model                 | Usage                                                                 |
| --------------------- | --------------------------------------------------------------------- |
| agnes-image-2.0-flash | Text-to-image, image-to-image, multi-image composition, image editing |


---


## 6. Request Parameters


| Parameter                  | Type     | Required                    | Description                                                    |
| -------------------------- | -------- | --------------------------- | -------------------------------------------------------------- |
| model                      | string   | Yes                         | Model name, fixed as agnes-image-2.0-flash                     |
| prompt                     | string   | Yes                         | Text prompt describing the target image or editing instruction |
| size                       | string   | Yes                         | Output image size, such as 1024x768, 1024x1024, or 768x1024    |
| image                      | string[] | Required for image-to-image | Input image array. Supports public URLs or Data URI Base64     |
| return_base64              | boolean  | No                          | Used when returning Base64 output for text-to-image            |
| extra_body.response_format | string   | No                          | Output format. Common values: url or b64_json                  |


---


## 7. Important Notes


### 1. Text-to-image does not require `image`


For text-to-image generation, only the following fields are required:


```json
{
  "model": "agnes-image-2.0-flash",
  "prompt": "A clean product photo of a glass cube on a white studio background, soft shadows, high detail",
  "size": "1024x768"
}
```


---


### 2. Image-to-image requires `image`


For image-to-image or multi-image composition, pass the `image` array at the top level:


```json
{
  "image": [
    "https://example.com/input.png"
  ]
}
```


For multi-image composition, multiple image URLs can be provided:


```json
{
  "image": [
    "https://example.com/character-1.png",
    "https://example.com/character-2.png"
  ]
}
```


---


### 3. Image-to-image does not require `tags`


With the current integration format, image-to-image requests do not require:


```json
{
  "tags": ["img2img"]
}
```


Only `model`, `prompt`, `size`, and `image` are required.


---


### 4. Do not place `response_format` at the top level


Do not write it like this:


```json
{
  "response_format": "url"
}
```


Recommended format:


```json
{
  "extra_body": {
    "response_format": "url"
  }
}
```


Placing `response_format` at the top level may cause a 400 error.


---


## 8. Request Examples


### 1. Text-to-image: URL Output


```bash
curl https://apihub.agnes-ai.com/v1/images/generations \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "agnes-image-2.0-flash",
    "prompt": "A clean product photo of a glass cube on a white studio background, soft shadows, high detail",
    "size": "1024x768",
    "extra_body": {
      "response_format": "url"
    }
  }'
```


The generated image URL is located at:


```plain text
data[0].url
```


---


### 2. Text-to-image: Base64 Output


```bash
curl https://apihub.agnes-ai.com/v1/images/generations \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "agnes-image-2.0-flash",
    "prompt": "A clean product photo of a glass cube on a white studio background, soft shadows, high detail",
    "size": "1024x768",
    "return_base64": true
  }'
```


The generated image Base64 data is located at:


```plain text
data[0].b64_json
```


---


### 3. Image-to-image: URL Input, URL Output


Used to edit or transform an existing image.


```bash
curl https://apihub.agnes-ai.com/v1/images/generations \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "agnes-image-2.0-flash",
    "prompt": "Transform this image into a cinematic cyberpunk style while preserving the main subject and composition",
    "size": "1024x768",
    "extra_body": {
     "image": [
      "https://example.com/input-image.png"
    ],
      "response_format": "url"
    }
  }'
```


The generated image URL is located at:


```plain text
data[0].url
```


---


### 4. Image-to-image: URL Input, Base64 Output


```bash
curl https://apihub.agnes-ai.com/v1/images/generations \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "agnes-image-2.0-flash",
    "prompt": "Make the object orange while preserving the original composition",
    "size": "1024x768",
    "extra_body": {
     "image": [
      "https://example.com/input.png"
    ],
      "response_format": "b64_json"
    }
  }'
```


The generated image Base64 data is located at:


```plain text
data[0].b64_json
```


---


### 5. Image-to-image: Data URI Base64 Input


If the input image is not a public URL, you can use Data URI Base64 as the input.


Data URI format:


```plain text
data:image/png;base64,BASE64_HERE
```


Request example:


```bash
curl https://apihub.agnes-ai.com/v1/images/generations \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "agnes-image-2.0-flash",
    "prompt": "Make the object matte black while preserving the original composition",
    "size": "1024x768",
    "extra_body": {
    "image": [
      "data:image/png;base64,BASE64_HERE"
    ],
      "response_format": "b64_json"
    }
  }'
```


---


### 6. Multi-image Composition Request


Used to combine multiple input images into a new scene.


```bash
curl https://apihub.agnes-ai.com/v1/images/generations \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "agnes-image-2.0-flash",
    "prompt": "Combine the two characters into an intense fantasy battle scene, dynamic lighting, detailed background, cinematic composition",
    "size": "1024x768",
    "extra_body": {
    "image": [
      "https://example.com/character-1.png",
      "https://example.com/character-2.png"
    ],
      "response_format": "url"
    }
  }'
```


---


## 9. Response Format


### 1. URL Output


```json
{
  "created": 1780000000,
  "data": [
    {
      "url": "https://storage.googleapis.com/agnes-aigc/xxx.png",
      "b64_json": null,
      "revised_prompt": null
    }
  ]
}
```


### 2. Base64 Output


```json
{
  "created": 1780000000,
  "data": [
    {
      "url": null,
      "b64_json": "iVBORw0KGgoAAAANSUhEUgAA...",
      "revised_prompt": null
    }
  ]
}
```


---


## 10. Response Fields


| Field                 | Type          | Description                                                  |
| --------------------- | ------------- | ------------------------------------------------------------ |
| created               | integer       | Request creation timestamp                                   |
| data                  | array         | List of generated image results                              |
| data[].url            | string / null | Generated image URL. Usually null when Base64 output is used |
| data[].b64_json       | string / null | Base64 image data. Usually null when URL output is used      |
| data[].revised_prompt | string / null | Revised prompt, if available. Otherwise null                 |


---


## 11. Pricing


| Type             | Original Price | Current Price |
| ---------------- | -------------- | ------------- |
| Generated Images | $0.003 / image | $0 / image    |


---


## 12. Features and Compatibility


Agnes-Image-2.0-Flash supports the following capabilities:

- Text-to-image generation
- Image-to-image editing
- Multi-image input and composition
- Prompt-based image transformation
- Stable style and composition control
- Public URL image input
- Data URI Base64 image input
- URL or Base64 output
- Fast generation for production workflows
- OpenAI Images API-compatible request structure

---


## 13. Best Practices


### 1. Text-to-image Prompting


For better generation quality, provide clear visual instructions in the prompt, including subject, scene, style, lighting, composition, and quality requirements.


Example:


```plain text
A professional product photo of a wireless headphone on a clean white background, soft studio lighting, sharp details, commercial photography style
```


---


### 2. Image Editing Prompting


For editing tasks, clearly describe what should be changed and what should remain unchanged.


Example:


```plain text
Change the background to a futuristic city at night while keeping the person’s face, outfit, and pose unchanged
```


---


### 3. Multi-image Composition Prompting


For multi-image composition tasks, describe the relationship between different input images.


Example:


```plain text
Place the person from the first image beside the robot from the second image in a cinematic sci-fi battle scene
```


---


## 14. Recommended Prompt Structure


### Text-to-image Prompt Structure


```plain text
[Main subject] + [Scene / background] + [Style] + [Lighting] + [Composition] + [Quality requirements]
```


Example:


```plain text
A young explorer standing in an ancient temple, cinematic fantasy style, warm dramatic lighting, wide-angle composition, ultra detailed, high quality
```


### Image-to-image Prompt Structure


```plain text
[Editing instruction] + [Elements to preserve] + [Target style / scene] + [Lighting] + [Composition] + [Quality requirements]
```


Example:


```plain text
Change the background into a cinematic fantasy temple while preserving the person’s face, outfit, and pose, warm dramatic lighting, wide-angle composition, ultra detailed, high quality
```


---


## 15. FAQ


### 1. Does Agnes-Image-2.0-Flash support text-to-image?


Yes.


Text-to-image requests do not require `image`. Only `model`, `prompt`, and `size` are required.


---


### 2. Does Agnes-Image-2.0-Flash support image-to-image?


Yes.


Image-to-image requests require a top-level `image` array.


---


### 3. Does image-to-image require `tags: ["img2img"]`?


No.


Current image-to-image requests only require `model`, `prompt`, `size`, and `image`.


---


### 4. Why does placing `response_format` at the top level cause an error?


In the current API structure, `response_format` should not be placed at the top level.


Recommended format:


```json
{
  "extra_body": {
    "response_format": "url"
  }
}
```


---


### 5. What should I do if the input image URL is not accessible?


If the input image URL cannot be accessed by the server, the request may fail.


Recommended options:

- Use a publicly accessible HTTPS image URL
- Use Data URI Base64 input

---


### 6. What should I do if the request times out?


Image generation may take from several seconds to tens of seconds.


It is recommended to set a longer client timeout, such as:


```plain text
60s - 360s
```


---


## 16. Integration Checklist


Before integration, confirm that:

- You have a valid API key
- The request URL is `https://apihub.agnes-ai.com/v1/images/generations`
- The `Authorization: Bearer YOUR_API_KEY` header is included
- The `Content-Type: application/json` header is included
- The model name is `agnes-image-2.0-flash`
- Text-to-image requests do not include `image`
- Image-to-image requests include a top-level `image` array
- Image-to-image requests do not require `tags: ["img2img"]`
- `response_format` is placed inside `extra_body`
- Input image URLs are publicly accessible, or Data URI Base64 is used
- Client timeout is recommended to be set between 60s and 360s