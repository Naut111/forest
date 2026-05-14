package com.frog.ai.domain;

import com.frog.common.core.domain.BaseEntity;
import io.swagger.annotations.ApiModel;
import io.swagger.annotations.ApiModelProperty;

/**
 * AI对话消息
 */
@ApiModel("AI对话消息")
public class AiChatMessage extends BaseEntity {

    private static final long serialVersionUID = 1L;

    @ApiModelProperty("消息ID")
    private Long messageId;

    @ApiModelProperty("会话ID")
    private Long sessionId;

    @ApiModelProperty("角色: user/assistant/system")
    private String role;

    @ApiModelProperty("消息内容")
    private String content;

    public Long getMessageId() {
        return messageId;
    }

    public void setMessageId(Long messageId) {
        this.messageId = messageId;
    }

    public Long getSessionId() {
        return sessionId;
    }

    public void setSessionId(Long sessionId) {
        this.sessionId = sessionId;
    }

    public String getRole() {
        return role;
    }

    public void setRole(String role) {
        this.role = role;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    @Override
    public String toString() {
        return "AiChatMessage{" +
                "messageId=" + messageId +
                ", sessionId=" + sessionId +
                ", role='" + role + '\'' +
                '}';
    }
}
