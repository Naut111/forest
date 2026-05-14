package com.frog.ai.tools;

/**
 * AI工具定义 - 描述一个可供AI调用的Function Tool
 */
public class AiToolDefinition {

    /** 工具名称（唯一标识） */
    private String name;

    /** 工具描述（告诉AI何时使用该工具） */
    private String description;

    /** 参数的JSON Schema字符串 */
    private String parametersSchema;

    public AiToolDefinition() {
    }

    public AiToolDefinition(String name, String description, String parametersSchema) {
        this.name = name;
        this.description = description;
        this.parametersSchema = parametersSchema;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public String getParametersSchema() {
        return parametersSchema;
    }

    public void setParametersSchema(String parametersSchema) {
        this.parametersSchema = parametersSchema;
    }
}
