package com.frog.ai.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * AI模块配置
 */
@Component
@ConfigurationProperties(prefix = "ai")
public class AiConfig {

    /** AI服务提供商: default, claude, openai, ollama */
    private String provider = "default";

    /** API Key */
    private String apiKey;

    /** API Base URL (用于自定义端点或Ollama) */
    private String baseUrl;

    /** 模型名称 */
    private String model;

    /** 最大Token数 */
    private Integer maxTokens = 2048;

    public String getProvider() {
        return provider;
    }

    public void setProvider(String provider) {
        this.provider = provider;
    }

    public String getApiKey() {
        return apiKey;
    }

    public void setApiKey(String apiKey) {
        this.apiKey = apiKey;
    }

    public String getBaseUrl() {
        return baseUrl;
    }

    public void setBaseUrl(String baseUrl) {
        this.baseUrl = baseUrl;
    }

    public String getModel() {
        return model;
    }

    public void setModel(String model) {
        this.model = model;
    }

    public Integer getMaxTokens() {
        return maxTokens;
    }

    public void setMaxTokens(Integer maxTokens) {
        this.maxTokens = maxTokens;
    }
}
