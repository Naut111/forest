package com.frog.ai.mapper;

import com.frog.ai.domain.AiChatSession;
import org.apache.ibatis.annotations.Param;

import java.util.Date;
import java.util.List;

/**
 * AI对话会话 Mapper接口
 */
public interface AiChatSessionMapper {

    List<AiChatSession> selectSessionsByUserId(Long userId);

    AiChatSession selectSessionById(Long sessionId);

    int insertSession(AiChatSession session);

    int deleteSession(Long sessionId);

    int updateSessionTime(@Param("sessionId") Long sessionId, @Param("updateTime") Date updateTime);
}
