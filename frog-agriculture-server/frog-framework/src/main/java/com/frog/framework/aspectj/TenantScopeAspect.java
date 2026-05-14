package com.frog.framework.aspectj;

import org.aspectj.lang.JoinPoint;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Before;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;
import com.frog.common.annotation.TenantScope;
import com.frog.common.core.domain.BaseEntity;
import com.frog.common.core.domain.TenantEntity;
import com.frog.common.core.domain.model.LoginUser;
import com.frog.common.utils.SecurityUtils;
import com.frog.common.utils.StringUtils;
import javax.servlet.http.HttpServletRequest;

/**
 * 租户数据过滤处理
 *
 * @author frog
 */
@Aspect
@Component
public class TenantScopeAspect
{
    private static final Logger log = LoggerFactory.getLogger(TenantScopeAspect.class);

    /**
     * 租户数据权限过滤关键字
     */
    public static final String TENANT_SCOPE = "tenantScope";

    /**
     * 自动为所有 Controller 的 add/edit 方法中的 TenantEntity 参数注入 companyId
     * 拦截所有 com.frog.*.controller 包下的方法，找到 TenantEntity 参数并设置 companyId
     */
    @Before("execution(* com.frog..controller..*(..))")
    public void autoSetCompanyId(JoinPoint point)
    {
        try
        {
            Long companyId = SecurityUtils.getCompanyId();
            if (companyId == null || companyId == 0L)
            {
                // 平台管理员，检查是否模拟租户
                Long viewAs = getViewAsCompanyId();
                if (viewAs != null && viewAs > 0L)
                {
                    companyId = viewAs;
                }
            }
            if (companyId == null || companyId == 0L)
            {
                return;
            }
            // 扫描所有参数，找到 TenantEntity 实例并设置 companyId
            for (Object arg : point.getArgs())
            {
                if (arg instanceof TenantEntity)
                {
                    TenantEntity entity = (TenantEntity) arg;
                    if (entity.getCompanyId() == null || entity.getCompanyId() == 0L)
                    {
                        entity.setCompanyId(companyId);
                    }
                }
            }
        }
        catch (Exception e)
        {
            // 非登录请求等场景忽略
        }
    }

    @Before("@annotation(controllerTenantScope)")
    public void doBefore(JoinPoint point, TenantScope controllerTenantScope) throws Throwable
    {
        clearTenantScope(point);
        handleTenantScope(point, controllerTenantScope);
    }

    protected void handleTenantScope(final JoinPoint joinPoint, TenantScope controllerTenantScope)
    {
        // 获取当前的用户
        LoginUser loginUser = SecurityUtils.getLoginUser();
        if (StringUtils.isNull(loginUser))
        {
            return;
        }

        // 获取企业ID
        Long companyId = loginUser.getCompanyId();

        // 如果companyId为null或0，视为平台管理员，不过滤
        if (companyId == null || companyId == 0L)
        {
            // 检查是否有X-View-As-Company-Id请求头（平台管理员模拟租户视角）
            Long viewAsCompanyId = getViewAsCompanyId();
            if (viewAsCompanyId != null && viewAsCompanyId > 0L)
            {
                companyId = viewAsCompanyId;
            }
            else
            {
                return;
            }
        }

        tenantScopeFilter(joinPoint, companyId, controllerTenantScope.companyAlias());
    }

    /**
     * 租户数据范围过滤
     *
     * @param joinPoint 切点
     * @param companyId 企业ID
     * @param companyAlias 表别名
     */
    public static void tenantScopeFilter(JoinPoint joinPoint, Long companyId, String companyAlias)
    {
        StringBuilder sqlString = new StringBuilder();

        if (StringUtils.isNotBlank(companyAlias))
        {
            sqlString.append(StringUtils.format(" AND {}.company_id = {} ", companyAlias, companyId));
        }
        else
        {
            sqlString.append(StringUtils.format(" AND company_id = {} ", companyId));
        }

        Object params = joinPoint.getArgs()[0];
        if (StringUtils.isNotNull(params) && params instanceof BaseEntity)
        {
            BaseEntity baseEntity = (BaseEntity) params;
            baseEntity.getParams().put(TENANT_SCOPE, sqlString.toString());
        }
    }

    /**
     * 从请求头获取模拟租户ID
     */
    private Long getViewAsCompanyId()
    {
        try
        {
            ServletRequestAttributes attributes = (ServletRequestAttributes) RequestContextHolder.getRequestAttributes();
            if (attributes != null)
            {
                HttpServletRequest request = attributes.getRequest();
                String viewAsCompanyId = request.getHeader("X-View-As-Company-Id");
                if (StringUtils.isNotBlank(viewAsCompanyId))
                {
                    return Long.parseLong(viewAsCompanyId);
                }
            }
        }
        catch (Exception e)
        {
            // 忽略解析异常
        }
        return null;
    }

    /**
     * 拼接权限sql前先清空params.tenantScope参数防止注入
     */
    private void clearTenantScope(final JoinPoint joinPoint)
    {
        Object params = joinPoint.getArgs()[0];
        if (StringUtils.isNotNull(params) && params instanceof BaseEntity)
        {
            BaseEntity baseEntity = (BaseEntity) params;
            baseEntity.getParams().put(TENANT_SCOPE, "");
        }
    }
}
