package com.frog.common.annotation;

import java.lang.annotation.Documented;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * 租户数据过滤注解
 * 用法: @TenantScope(companyAlias = "t") 会在SQL中添加 AND t.company_id = ?
 * 如果 companyAlias 为空, 则不使用表别名: AND company_id = ?
 *
 * @author frog
 */
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@Documented
public @interface TenantScope
{
    /**
     * 表别名，对应SQL中的表别名
     */
    public String companyAlias() default "";
}
