package com.frog.ai.service.impl;

import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;
import com.frog.ai.config.AiConfig;
import com.frog.ai.domain.AiChatMessage;
import com.frog.ai.service.IAiModelService;
import com.frog.ai.tools.AiToolDefinition;
import okhttp3.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Service;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.TimeUnit;
import java.util.function.Consumer;

/**
 * OpenAI GPT 模型服务实现
 */
@Service
@Primary
@ConditionalOnProperty(name = "ai.provider", havingValue = "openai")
public class OpenAiModelService implements IAiModelService {

    private static final Logger log = LoggerFactory.getLogger(OpenAiModelService.class);

    @Autowired
    private AiConfig aiConfig;

    private final OkHttpClient httpClient = new OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)
            .readTimeout(120, TimeUnit.SECONDS)
            .writeTimeout(30, TimeUnit.SECONDS)
            .build();

    private String getBaseUrl() {
        String baseUrl = aiConfig.getBaseUrl();
        if (baseUrl == null || baseUrl.isEmpty()) {
            return "https://api.openai.com";
        }
        return baseUrl.endsWith("/") ? baseUrl.substring(0, baseUrl.length() - 1) : baseUrl;
    }

    private String getModel() {
        String model = aiConfig.getModel();
        return (model == null || model.isEmpty()) ? "gpt-4o-mini" : model;
    }

    @Override
    public String chat(String systemPrompt, List<AiChatMessage> messages) {
        try {
            JSONObject requestBody = buildRequestBody(systemPrompt, messages, false);
            String responseStr = doPost(getBaseUrl() + "/v1/chat/completions", requestBody.toJSONString());

            JSONObject response = JSON.parseObject(responseStr);
            JSONArray choices = response.getJSONArray("choices");
            if (choices != null && !choices.isEmpty()) {
                return choices.getJSONObject(0).getJSONObject("message").getString("content");
            }
            return "AI 未返回有效回复";
        } catch (Exception e) {
            log.error("OpenAI API 调用失败", e);
            return "AI 服务暂时不可用：" + e.getMessage();
        }
    }

    @Override
    public String chatWithTools(String systemPrompt, List<AiChatMessage> messages, List<AiToolDefinition> tools) {
        try {
            JSONObject requestBody = buildRequestBody(systemPrompt, messages, false);

            // 添加tools定义
            if (tools != null && !tools.isEmpty()) {
                JSONArray toolsArray = new JSONArray();
                for (AiToolDefinition tool : tools) {
                    JSONObject toolObj = new JSONObject();
                    toolObj.put("type", "function");
                    JSONObject funcObj = new JSONObject();
                    funcObj.put("name", tool.getName());
                    funcObj.put("description", tool.getDescription());
                    funcObj.put("parameters", JSON.parseObject(tool.getParametersSchema()));
                    toolObj.put("function", funcObj);
                    toolsArray.add(toolObj);
                }
                requestBody.put("tools", toolsArray);
            }

            String responseStr = doPost(getBaseUrl() + "/v1/chat/completions", requestBody.toJSONString());
            return responseStr;
        } catch (Exception e) {
            log.error("OpenAI API 带工具调用失败", e);
            // 返回一个错误JSON，让调用方统一处理
            JSONObject error = new JSONObject();
            error.put("error", "AI 服务暂时不可用：" + e.getMessage());
            return error.toJSONString();
        }
    }

    @Override
    public void chatStream(String systemPrompt, List<AiChatMessage> messages,
                           Consumer<String> onChunk, Runnable onComplete, Consumer<Throwable> onError) {
        try {
            JSONObject requestBody = buildRequestBody(systemPrompt, messages, true);

            Request request = new Request.Builder()
                    .url(getBaseUrl() + "/v1/chat/completions")
                    .addHeader("Authorization", "Bearer " + aiConfig.getApiKey())
                    .addHeader("Content-Type", "application/json")
                    .post(RequestBody.create(MediaType.parse("application/json"), requestBody.toJSONString()))
                    .build();

            Response response = httpClient.newCall(request).execute();
            if (!response.isSuccessful()) {
                onError.accept(new RuntimeException("HTTP " + response.code() + ": " + response.body().string()));
                return;
            }

            BufferedReader reader = new BufferedReader(new InputStreamReader(response.body().byteStream()));
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.startsWith("data: ")) {
                    String data = line.substring(6).trim();
                    if ("[DONE]".equals(data)) {
                        break;
                    }
                    JSONObject chunk = JSON.parseObject(data);
                    JSONArray choices = chunk.getJSONArray("choices");
                    if (choices != null && !choices.isEmpty()) {
                        JSONObject delta = choices.getJSONObject(0).getJSONObject("delta");
                        String content = delta.getString("content");
                        if (content != null) {
                            onChunk.accept(content);
                        }
                    }
                }
            }
            reader.close();
            onComplete.run();
        } catch (Exception e) {
            log.error("OpenAI 流式调用失败", e);
            onError.accept(e);
        }
    }

    private JSONObject buildRequestBody(String systemPrompt, List<AiChatMessage> messages, boolean stream) {
        JSONObject body = new JSONObject();
        body.put("model", getModel());
        body.put("max_tokens", aiConfig.getMaxTokens());
        body.put("stream", stream);

        JSONArray msgs = new JSONArray();

        // System prompt
        if (systemPrompt != null && !systemPrompt.isEmpty()) {
            JSONObject sysMsg = new JSONObject();
            sysMsg.put("role", "system");
            sysMsg.put("content", systemPrompt);
            msgs.add(sysMsg);
        }

        // History messages (limit to last 20 to control context)
        List<AiChatMessage> history = messages;
        if (history.size() > 20) {
            history = history.subList(history.size() - 20, history.size());
        }
        for (AiChatMessage msg : history) {
            String role = msg.getRole();
            String content = msg.getContent();

            if ("tool".equals(role) && content != null && content.startsWith("[tool_call_id:")) {
                // 解析tool消息：格式为 [tool_call_id:xxx]实际内容
                int endIdx = content.indexOf("]");
                String toolCallId = content.substring("[tool_call_id:".length(), endIdx);
                String toolContent = content.substring(endIdx + 1);
                JSONObject m = new JSONObject();
                m.put("role", "tool");
                m.put("tool_call_id", toolCallId);
                m.put("content", toolContent);
                msgs.add(m);
            } else if ("assistant".equals(role) && content != null && content.startsWith("{") && content.contains("tool_calls")) {
                // assistant消息包含tool_calls的JSON，直接解析还原
                try {
                    JSONObject assistantObj = JSON.parseObject(content);
                    msgs.add(assistantObj);
                } catch (Exception e) {
                    // 解析失败，作为普通文本消息
                    JSONObject m = new JSONObject();
                    m.put("role", "assistant");
                    m.put("content", content);
                    msgs.add(m);
                }
            } else {
                JSONObject m = new JSONObject();
                m.put("role", role);
                m.put("content", content);
                msgs.add(m);
            }
        }

        body.put("messages", msgs);
        return body;
    }

    private String doPost(String url, String jsonBody) throws Exception {
        Request request = new Request.Builder()
                .url(url)
                .addHeader("Authorization", "Bearer " + aiConfig.getApiKey())
                .addHeader("Content-Type", "application/json")
                .post(RequestBody.create(MediaType.parse("application/json"), jsonBody))
                .build();

        try (Response response = httpClient.newCall(request).execute()) {
            String body = response.body().string();
            if (!response.isSuccessful()) {
                throw new RuntimeException("OpenAI API error (HTTP " + response.code() + "): " + body);
            }
            return body;
        }
    }
}
