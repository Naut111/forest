package com.frog.ai.controller;

import com.frog.ai.domain.AiChatMessage;
import com.frog.ai.domain.AiChatSession;
import com.frog.ai.service.IAiChatSessionService;
import com.frog.ai.service.IAiModelService;
import com.frog.ai.tools.AiToolExecutor;
import com.frog.common.core.controller.BaseController;
import com.frog.common.core.domain.AjaxResult;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import io.swagger.annotations.Api;
import io.swagger.annotations.ApiOperation;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.io.IOException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * AI对话控制器
 */
@Api(tags = "AI智能助手")
@RestController
@RequestMapping("/ai/chat")
public class AiChatController extends BaseController {

    private static final Logger log = LoggerFactory.getLogger(AiChatController.class);
    private final ExecutorService sseExecutor = Executors.newCachedThreadPool();

    @Autowired
    private IAiChatSessionService chatSessionService;

    @Autowired
    private IAiModelService aiModelService;

    @ApiOperation("发送消息")
    @PostMapping
    public AjaxResult sendMessage(@RequestBody Map<String, Object> params) {
        Long sessionId = params.get("sessionId") != null ?
                Long.valueOf(params.get("sessionId").toString()) : null;
        String content = (String) params.get("content");

        if (content == null || content.trim().isEmpty()) {
            return AjaxResult.error("消息内容不能为空");
        }

        Long userId = SecurityUtils.getUserId();
        AiChatMessage reply = chatSessionService.sendMessage(sessionId, userId, content.trim());

        Map<String, Object> result = new HashMap<>();
        result.put("message", reply);
        result.put("sessionId", reply.getSessionId());
        return AjaxResult.success(result);
    }

    @ApiOperation("流式发送消息 (SSE)")
    @GetMapping(value = "/stream", produces = "text/event-stream;charset=UTF-8")
    public SseEmitter streamMessage(@RequestParam(required = false) Long sessionId,
                                    @RequestParam String content) {
        SseEmitter emitter = new SseEmitter(180000L);
        Long userId = SecurityUtils.getUserId();

        sseExecutor.execute(() -> {
            try {
                // 自动创建会话
                if (sessionId == null) {
                    String title = content.length() > 20 ? content.substring(0, 20) + "..." : content;
                    AiChatSession session = chatSessionService.createSession(userId, title);
                    emitter.send(SseEmitter.event().name("session").data("{\"sessionId\":" + session.getSessionId() + "}"));
                }

                Long sid = sessionId;
                if (sid == null) {
                    List<AiChatSession> sessions = chatSessionService.selectSessionsByUserId(userId);
                    if (!sessions.isEmpty()) sid = sessions.get(0).getSessionId();
                }

                // 保存用户消息
                AiChatMessage userMsg = new AiChatMessage();
                userMsg.setSessionId(sid);
                userMsg.setRole("user");
                userMsg.setContent(content);
                userMsg.setCreateTime(DateUtils.getNowDate());
                chatSessionService.insertMessage(userMsg);

                // 获取历史消息
                List<AiChatMessage> history = chatSessionService.selectMessagesBySessionId(sid);

                // 流式调用AI
                final Long finalSid = sid;
                StringBuilder fullReply = new StringBuilder();

                aiModelService.chatStream(
                    "你是格汭灵境智慧农业平台的AI助手。请用中文回复，回答要简洁实用。",
                    history,
                    chunk -> {
                        try {
                            fullReply.append(chunk);
                            emitter.send(SseEmitter.event().name("message").data(chunk));
                        } catch (IOException e) {
                            log.error("SSE发送失败", e);
                        }
                    },
                    () -> {
                        try {
                            // 保存完整回复
                            AiChatMessage assistantMsg = new AiChatMessage();
                            assistantMsg.setSessionId(finalSid);
                            assistantMsg.setRole("assistant");
                            assistantMsg.setContent(fullReply.toString());
                            assistantMsg.setCreateTime(DateUtils.getNowDate());
                            chatSessionService.insertMessage(assistantMsg);

                            emitter.send(SseEmitter.event().name("done").data("{\"sessionId\":" + finalSid + "}"));
                            emitter.complete();
                        } catch (IOException e) {
                            log.error("SSE完成失败", e);
                        }
                    },
                    error -> {
                        try {
                            emitter.send(SseEmitter.event().name("error").data(error.getMessage()));
                            emitter.complete();
                        } catch (IOException e) {
                            log.error("SSE错误发送失败", e);
                        }
                    }
                );
            } catch (Exception e) {
                try {
                    emitter.send(SseEmitter.event().name("error").data("服务异常：" + e.getMessage()));
                    emitter.complete();
                } catch (IOException ex) {
                    log.error("SSE异常处理失败", ex);
                }
            }
        });

        return emitter;
    }

    @ApiOperation("获取会话列表")
    @GetMapping("/sessions")
    public AjaxResult listSessions() {
        Long userId = SecurityUtils.getUserId();
        List<AiChatSession> sessions = chatSessionService.selectSessionsByUserId(userId);
        return AjaxResult.success(sessions);
    }

    @ApiOperation("获取会话消息")
    @GetMapping("/sessions/{sessionId}/messages")
    public AjaxResult listMessages(@PathVariable Long sessionId) {
        List<AiChatMessage> messages = chatSessionService.selectMessagesBySessionId(sessionId);
        return AjaxResult.success(messages);
    }

    @ApiOperation("删除会话")
    @DeleteMapping("/sessions/{sessionId}")
    public AjaxResult deleteSession(@PathVariable Long sessionId) {
        return toAjax(chatSessionService.deleteSession(sessionId));
    }

    @ApiOperation("创建新会话")
    @PostMapping("/sessions")
    public AjaxResult createSession(@RequestBody(required = false) Map<String, String> params) {
        Long userId = SecurityUtils.getUserId();
        String title = params != null ? params.get("title") : null;
        AiChatSession session = chatSessionService.createSession(userId, title);
        return AjaxResult.success(session);
    }
}
