package com.frog.ai.service;

import com.frog.ai.domain.AiChatMessage;
import com.frog.ai.tools.AiToolDefinition;

import java.util.List;
import java.util.function.Consumer;

/**
 * AI模型服务抽象接口
 * 支持后续切换不同模型实现（Claude、OpenAI、Ollama等）
 */
public interface IAiModelService {

    /**
     * 同步对话
     *
     * @param systemPrompt 系统提示词
     * @param messages     历史消息列表
     * @return AI回复内容
     */
    String chat(String systemPrompt, List<AiChatMessage> messages);

    /**
     * 带工具调用的同步对话
     *
     * @param systemPrompt 系统提示词
     * @param messages     历史消息列表
     * @param tools        可用工具定义列表
     * @return 完整的响应JSON字符串（可能包含tool_calls）
     */
    String chatWithTools(String systemPrompt, List<AiChatMessage> messages, List<AiToolDefinition> tools);

    /**
     * 流式对话（SSE）
     *
     * @param systemPrompt 系统提示词
     * @param messages     历史消息列表
     * @param onChunk      每收到一个文本块时的回调
     * @param onComplete   完成时的回调
     * @param onError      出错时的回调
     */
    void chatStream(String systemPrompt, List<AiChatMessage> messages,
                    Consumer<String> onChunk, Runnable onComplete, Consumer<Throwable> onError);
}
