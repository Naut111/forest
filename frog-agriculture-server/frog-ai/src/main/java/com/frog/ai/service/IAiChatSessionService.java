package com.frog.ai.service;

import com.frog.ai.domain.AiChatMessage;
import com.frog.ai.domain.AiChatSession;

import java.util.List;

/**
 * AI对话会话服务接口
 */
public interface IAiChatSessionService {

    /**
     * 查询用户的会话列表
     */
    List<AiChatSession> selectSessionsByUserId(Long userId);

    /**
     * 查询会话详情
     */
    AiChatSession selectSessionById(Long sessionId);

    /**
     * 创建会话
     */
    AiChatSession createSession(Long userId, String title);

    /**
     * 删除会话
     */
    int deleteSession(Long sessionId);

    /**
     * 查询会话的消息列表
     */
    List<AiChatMessage> selectMessagesBySessionId(Long sessionId);

    /**
     * 保存消息
     */
    int insertMessage(AiChatMessage message);

    /**
     * 发送消息并获取AI回复
     */
    AiChatMessage sendMessage(Long sessionId, Long userId, String content);
}
