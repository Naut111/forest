package com.frog.livestock.domain;

import java.math.BigDecimal;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 饲料对象 livestock_feed
 *
 * @author frog
 * @date 2026-04-14
 */
public class LivestockFeed extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 饲料ID */
    private Long feedId;

    /** 饲料名称 */
    @Excel(name = "饲料名称")
    private String feedName;

    /** 饲料类型 */
    @Excel(name = "饲料类型")
    private String feedType;

    /** 规格 */
    @Excel(name = "规格")
    private String specification;

    /** 单位 */
    @Excel(name = "单位")
    private String unit;

    /** 库存数量 */
    @Excel(name = "库存数量")
    private BigDecimal stockQuantity;

    /** 单价 */
    @Excel(name = "单价")
    private BigDecimal unitPrice;

    /** 供应商 */
    @Excel(name = "供应商")
    private String supplier;

    /** 状态 */
    @Excel(name = "状态")
    private String status;

    public void setFeedId(Long feedId)
    {
        this.feedId = feedId;
    }

    public Long getFeedId()
    {
        return feedId;
    }
    public void setFeedName(String feedName)
    {
        this.feedName = feedName;
    }

    public String getFeedName()
    {
        return feedName;
    }
    public void setFeedType(String feedType)
    {
        this.feedType = feedType;
    }

    public String getFeedType()
    {
        return feedType;
    }
    public void setSpecification(String specification)
    {
        this.specification = specification;
    }

    public String getSpecification()
    {
        return specification;
    }
    public void setUnit(String unit)
    {
        this.unit = unit;
    }

    public String getUnit()
    {
        return unit;
    }
    public void setStockQuantity(BigDecimal stockQuantity)
    {
        this.stockQuantity = stockQuantity;
    }

    public BigDecimal getStockQuantity()
    {
        return stockQuantity;
    }
    public void setUnitPrice(BigDecimal unitPrice)
    {
        this.unitPrice = unitPrice;
    }

    public BigDecimal getUnitPrice()
    {
        return unitPrice;
    }
    public void setSupplier(String supplier)
    {
        this.supplier = supplier;
    }

    public String getSupplier()
    {
        return supplier;
    }
    public void setStatus(String status)
    {
        this.status = status;
    }

    public String getStatus()
    {
        return status;
    }

    @Override
    public String toString() {
        return new ToStringBuilder(this,ToStringStyle.MULTI_LINE_STYLE)
            .append("feedId", getFeedId())
            .append("feedName", getFeedName())
            .append("feedType", getFeedType())
            .append("specification", getSpecification())
            .append("unit", getUnit())
            .append("stockQuantity", getStockQuantity())
            .append("unitPrice", getUnitPrice())
            .append("supplier", getSupplier())
            .append("remark", getRemark())
            .append("status", getStatus())
            .append("createBy", getCreateBy())
            .append("createTime", getCreateTime())
            .append("updateBy", getUpdateBy())
            .append("updateTime", getUpdateTime())
            .toString();
    }
}
