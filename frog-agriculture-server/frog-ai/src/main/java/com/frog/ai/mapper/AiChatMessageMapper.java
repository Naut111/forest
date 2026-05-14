package com.frog.ai.mapper;

import com.frog.ai.domain.AiChatMessage;

import java.util.List;

/**
 * AI对话消息 Mapper接口
 */
public interface AiChatMessageMapper {

    List<AiChatMessage> selectMessagesBySessionId(Long sessionId);

    int insertMessage(AiChatMessage message);

    int deleteMessagesBySessionId(Long sessionId);
}
