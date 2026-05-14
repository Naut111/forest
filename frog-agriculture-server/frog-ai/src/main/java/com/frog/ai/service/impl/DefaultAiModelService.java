package com.frog.ai.service.impl;

import com.frog.ai.domain.AiChatMessage;
import com.frog.ai.service.IAiModelService;
import com.frog.ai.tools.AiToolDefinition;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.function.Consumer;

/**
 * 默认AI模型服务（占位实现）
 * 后续替换为实际的模型API调用
 */
@Service
public class DefaultAiModelService implements IAiModelService {

    @Override
    public String chat(String systemPrompt, List<AiChatMessage> messages) {
        if (messages == null || messages.isEmpty()) {
            return "你好！我是格汭灵境智慧农业AI助手，有什么可以帮你的吗？";
        }
        AiChatMessage lastMessage = messages.get(messages.size() - 1);
        String userInput = lastMessage.getContent();

        // 占位回复，后续接入真实模型
        return "收到你的问题：「" + userInput + "」\n\n" +
                "AI模型尚未配置，请在 application.yml 中配置 ai.provider 和对应的 API Key 后即可使用智能问答功能。\n\n" +
                "支持的模型：\n" +
                "- Claude (Anthropic)\n" +
                "- GPT (OpenAI)\n" +
                "- 本地模型 (Ollama)";
    }

    @Override
    public String chatWithTools(String systemPrompt, List<AiChatMessage> messages, List<AiToolDefinition> tools) {
        // 占位实现，直接委托给chat()，不支持工具调用
        String reply = chat(systemPrompt, messages);
        return "{\"choices\":[{\"message\":{\"content\":\"" + reply.replace("\"", "\\\"").replace("\n", "\\n") + "\"}}]}";
    }

    @Override
    public void chatStream(String systemPrompt, List<AiChatMessage> messages,
                           Consumer<String> onChunk, Runnable onComplete, Consumer<Throwable> onError) {
        try {
            String reply = chat(systemPrompt, messages);
            // 模拟流式输出
            for (String ch : reply.split("")) {
                onChunk.accept(ch);
            }
            onComplete.run();
        } catch (Exception e) {
            onError.accept(e);
        }
    }
}
