package com.frog.ai.service.impl;

import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;
import com.frog.ai.domain.AiChatMessage;
import com.frog.ai.domain.AiChatSession;
import com.frog.ai.mapper.AiChatMessageMapper;
import com.frog.ai.mapper.AiChatSessionMapper;
import com.frog.ai.service.IAiChatSessionService;
import com.frog.ai.service.IAiModelService;
import com.frog.ai.tools.AiToolDefinition;
import com.frog.ai.tools.AiToolExecutor;
import com.frog.common.utils.DateUtils;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

/**
 * AI对话会话服务实现
 */
@Service
public class AiChatSessionServiceImpl implements IAiChatSessionService {

    private static final Logger log = LoggerFactory.getLogger(AiChatSessionServiceImpl.class);

    private static final String SYSTEM_PROMPT = "你是格汭灵境智慧农业平台的AI助手。你可以帮助用户查询农业数据、设备状态、种植信息等。" +
            "当用户询问设备、地块、种植批次、告警、基地等相关信息时，请调用对应的工具函数获取真实数据后再回答。请用中文回复，回答要简洁实用。";

    /** 最大工具调用轮次，防止无限循环 */
    private static final int MAX_TOOL_ROUNDS = 5;

    @Autowired
    private AiChatSessionMapper sessionMapper;

    @Autowired
    private AiChatMessageMapper messageMapper;

    @Autowired
    private IAiModelService aiModelService;

    @Autowired
    private AiToolExecutor toolExecutor;

    @Override
    public List<AiChatSession> selectSessionsByUserId(Long userId) {
        return sessionMapper.selectSessionsByUserId(userId);
    }

    @Override
    public AiChatSession selectSessionById(Long sessionId) {
        return sessionMapper.selectSessionById(sessionId);
    }

    @Override
    public AiChatSession createSession(Long userId, String title) {
        AiChatSession session = new AiChatSession();
        session.setUserId(userId);
        session.setTitle(title != null ? title : "新对话");
        session.setCreateTime(DateUtils.getNowDate());
        session.setUpdateTime(DateUtils.getNowDate());
        sessionMapper.insertSession(session);
        return session;
    }

    @Override
    public int deleteSession(Long sessionId) {
        messageMapper.deleteMessagesBySessionId(sessionId);
        return sessionMapper.deleteSession(sessionId);
    }

    @Override
    public List<AiChatMessage> selectMessagesBySessionId(Long sessionId) {
        return messageMapper.selectMessagesBySessionId(sessionId);
    }

    @Override
    public int insertMessage(AiChatMessage message) {
        message.setCreateTime(DateUtils.getNowDate());
        return messageMapper.insertMessage(message);
    }

    @Override
    public AiChatMessage sendMessage(Long sessionId, Long userId, String content) {
        // 如果没有会话，自动创建
        if (sessionId == null) {
            String title = content.length() > 20 ? content.substring(0, 20) + "..." : content;
            AiChatSession session = createSession(userId, title);
            sessionId = session.getSessionId();
        }

        // 保存用户消息
        AiChatMessage userMessage = new AiChatMessage();
        userMessage.setSessionId(sessionId);
        userMessage.setRole("user");
        userMessage.setContent(content);
        insertMessage(userMessage);

        // 获取历史消息作为上下文
        List<AiChatMessage> history = selectMessagesBySessionId(sessionId);

        // 获取工具定义
        List<AiToolDefinition> tools = toolExecutor.getToolDefinitions();

        // 使用带工具调用的对话
        String reply = chatWithToolLoop(history, tools);

        // 保存AI回复
        AiChatMessage assistantMessage = new AiChatMessage();
        assistantMessage.setSessionId(sessionId);
        assistantMessage.setRole("assistant");
        assistantMessage.setContent(reply);
        insertMessage(assistantMessage);

        // 更新会话时间
        sessionMapper.updateSessionTime(sessionId, DateUtils.getNowDate());

        return assistantMessage;
    }

    /**
     * 带工具调用循环的对话：如果AI返回tool_calls，则执行工具并将结果回传，直到AI返回最终文本回复
     */
    private String chatWithToolLoop(List<AiChatMessage> history, List<AiToolDefinition> tools) {
        // 构建可变的消息列表（包含工具交互的中间消息）
        List<AiChatMessage> messages = new ArrayList<>(history);

        for (int round = 0; round < MAX_TOOL_ROUNDS; round++) {
            String responseStr = aiModelService.chatWithTools(SYSTEM_PROMPT, messages, tools);

            // 解析响应
            JSONObject response;
            try {
                response = JSON.parseObject(responseStr);
            } catch (Exception e) {
                log.error("解析AI响应失败", e);
                return "AI 响应解析失败";
            }

            // 检查是否有错误
            if (response.containsKey("error")) {
                return "AI 服务暂时不可用：" + response.getString("error");
            }

            JSONArray choices = response.getJSONArray("choices");
            if (choices == null || choices.isEmpty()) {
                return "AI 未返回有效回复";
            }

            JSONObject message = choices.getJSONObject(0).getJSONObject("message");
            if (message == null) {
                return "AI 未返回有效回复";
            }

            // 检查是否有tool_calls
            JSONArray toolCalls = message.getJSONArray("tool_calls");
            if (toolCalls == null || toolCalls.isEmpty()) {
                // 没有工具调用，直接返回文本内容
                String textContent = message.getString("content");
                return textContent != null ? textContent : "AI 未返回有效回复";
            }

            // 有工具调用：将assistant消息（含tool_calls）加入上下文
            AiChatMessage assistantMsg = new AiChatMessage();
            assistantMsg.setRole("assistant");
            // 保存完整的assistant消息JSON，包含tool_calls信息
            assistantMsg.setContent(message.toJSONString());
            messages.add(assistantMsg);

            // 执行每个工具调用，并将结果作为tool角色消息加入
            for (int i = 0; i < toolCalls.size(); i++) {
                JSONObject toolCall = toolCalls.getJSONObject(i);
                String toolCallId = toolCall.getString("id");
                JSONObject function = toolCall.getJSONObject("function");
                String toolName = function.getString("name");
                String argsStr = function.getString("arguments");

                JSONObject args;
                try {
                    args = JSON.parseObject(argsStr);
                } catch (Exception e) {
                    args = new JSONObject();
                }

                log.info("AI调用工具: {} 参数: {}", toolName, argsStr);
                String toolResult = toolExecutor.executeTool(toolName, args);
                log.info("工具 {} 执行结果: {}", toolName, toolResult.length() > 200 ? toolResult.substring(0, 200) + "..." : toolResult);

                // 添加tool角色消息
                AiChatMessage toolMsg = new AiChatMessage();
                toolMsg.setRole("tool");
                toolMsg.setContent(toolResult);
                // 将tool_call_id存储在消息中，用于下次请求时关联
                // 这里通过特殊格式传递tool_call_id
                toolMsg.setContent("[tool_call_id:" + toolCallId + "]" + toolResult);
                messages.add(toolMsg);
            }
            // 继续循环，再次调用AI获取最终回复
        }

        return "AI 处理超时，请重试";
    }
}
