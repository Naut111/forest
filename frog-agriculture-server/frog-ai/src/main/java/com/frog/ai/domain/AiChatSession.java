package com.frog.ai.domain;

import com.frog.common.core.domain.BaseEntity;
import io.swagger.annotations.ApiModel;
import io.swagger.annotations.ApiModelProperty;

/**
 * AI对话会话
 */
@ApiModel("AI对话会话")
public class AiChatSession extends BaseEntity {

    private static final long serialVersionUID = 1L;

    @ApiModelProperty("会话ID")
    private Long sessionId;

    @ApiModelProperty("用户ID")
    private Long userId;

    @ApiModelProperty("会话标题")
    private String title;

    public Long getSessionId() {
        return sessionId;
    }

    public void setSessionId(Long sessionId) {
        this.sessionId = sessionId;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    @Override
    public String toString() {
        return "AiChatSession{" +
                "sessionId=" + sessionId +
                ", userId=" + userId +
                ", title='" + title + '\'' +
                '}';
    }
}
