package com.frog.livestock.domain;

import java.math.BigDecimal;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 养殖设施对象 livestock_facility
 *
 * @author frog
 * @date 2026-04-14
 */
public class LivestockFacility extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 设施ID */
    private Long facilityId;

    /** 设施名称 */
    @Excel(name = "设施名称")
    private String facilityName;

    /** 设施类型 */
    @Excel(name = "设施类型")
    private String facilityType;

    /** 设施面积 */
    @Excel(name = "设施面积")
    private BigDecimal facilityArea;

    /** 容量 */
    @Excel(name = "容量")
    private Integer capacity;

    /** 当前数量 */
    @Excel(name = "当前数量")
    private Integer currentCount;

    /** 设施路径 */
    @Excel(name = "设施路径")
    private String facilityPath;

    /** 边框颜色 */
    @Excel(name = "边框颜色")
    private String strokeColor;

    /** 填充颜色 */
    @Excel(name = "填充颜色")
    private String fillColor;

    /** 填充透明度 */
    @Excel(name = "填充透明度")
    private BigDecimal fillOpacity;

    /** 地址 */
    @Excel(name = "地址")
    private String address;

    /** 状态 */
    @Excel(name = "状态")
    private String status;

    /** 删除标志（0代表存在 2代表删除） */
    private String delFlag;

    public void setFacilityId(Long facilityId)
    {
        this.facilityId = facilityId;
    }

    public Long getFacilityId()
    {
        return facilityId;
    }
    public void setFacilityName(String facilityName)
    {
        this.facilityName = facilityName;
    }

    public String getFacilityName()
    {
        return facilityName;
    }
    public void setFacilityType(String facilityType)
    {
        this.facilityType = facilityType;
    }

    public String getFacilityType()
    {
        return facilityType;
    }
    public void setFacilityArea(BigDecimal facilityArea)
    {
        this.facilityArea = facilityArea;
    }

    public BigDecimal getFacilityArea()
    {
        return facilityArea;
    }
    public void setCapacity(Integer capacity)
    {
        this.capacity = capacity;
    }

    public Integer getCapacity()
    {
        return capacity;
    }
    public void setCurrentCount(Integer currentCount)
    {
        this.currentCount = currentCount;
    }

    public Integer getCurrentCount()
    {
        return currentCount;
    }
    public void setFacilityPath(String facilityPath)
    {
        this.facilityPath = facilityPath;
    }

    public String getFacilityPath()
    {
        return facilityPath;
    }
    public void setStrokeColor(String strokeColor)
    {
        this.strokeColor = strokeColor;
    }

    public String getStrokeColor()
    {
        return strokeColor;
    }
    public void setFillColor(String fillColor)
    {
        this.fillColor = fillColor;
    }

    public String getFillColor()
    {
        return fillColor;
    }
    public void setFillOpacity(BigDecimal fillOpacity)
    {
        this.fillOpacity = fillOpacity;
    }

    public BigDecimal getFillOpacity()
    {
        return fillOpacity;
    }
    public void setAddress(String address)
    {
        this.address = address;
    }

    public String getAddress()
    {
        return address;
    }
    public void setStatus(String status)
    {
        this.status = status;
    }

    public String getStatus()
    {
        return status;
    }
    public void setDelFlag(String delFlag)
    {
        this.delFlag = delFlag;
    }

    public String getDelFlag()
    {
        return delFlag;
    }

    @Override
    public String toString() {
        return new ToStringBuilder(this,ToStringStyle.MULTI_LINE_STYLE)
            .append("facilityId", getFacilityId())
            .append("facilityName", getFacilityName())
            .append("facilityType", getFacilityType())
            .append("facilityArea", getFacilityArea())
            .append("capacity", getCapacity())
            .append("currentCount", getCurrentCount())
            .append("facilityPath", getFacilityPath())
            .append("strokeColor", getStrokeColor())
            .append("fillColor", getFillColor())
            .append("fillOpacity", getFillOpacity())
            .append("address", getAddress())
            .append("remark", getRemark())
            .append("status", getStatus())
            .append("createBy", getCreateBy())
            .append("createTime", getCreateTime())
            .append("updateBy", getUpdateBy())
            .append("updateTime", getUpdateTime())
            .append("delFlag", getDelFlag())
            .toString();
    }
}
