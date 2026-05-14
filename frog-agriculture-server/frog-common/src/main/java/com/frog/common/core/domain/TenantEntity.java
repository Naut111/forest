package com.frog.common.core.domain;

/**
 * 租户Entity基类 - 所有需要租户隔离的实体继承此类
 *
 * @author frog
 */
public class TenantEntity extends BaseEntity
{
    private static final long serialVersionUID = 1L;

    /** 企业ID */
    private Long companyId;

    public Long getCompanyId()
    {
        return companyId;
    }

    public void setCompanyId(Long companyId)
    {
        this.companyId = companyId;
    }
}
