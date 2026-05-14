package com.frog.livestock.domain;

import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 养殖批次对象 livestock_breed_batch
 *
 * @author frog
 * @date 2026-04-14
 */
public class BreedBatch extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 批次ID */
    private Long batchId;

    /** 批次名称 */
    @Excel(name = "批次名称")
    private String batchName;

    /** 设施ID */
    @Excel(name = "设施ID")
    private Long facilityId;

    /** 品种ID */
    @Excel(name = "品种ID")
    private Long breedId;

    /** 初始数量 */
    @Excel(name = "初始数量")
    private Integer initialCount;

    /** 当前数量 */
    @Excel(name = "当前数量")
    private Integer currentCount;

    /** 开始时间 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "开始时间", width = 30, dateFormat = "yyyy-MM-dd")
    private Date startTime;

    /** 预计出栏时间 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "预计出栏时间", width = 30, dateFormat = "yyyy-MM-dd")
    private Date expectedOut;

    /** 批次负责人 */
    @Excel(name = "批次负责人")
    private Long batchHead;

    /** 状态 */
    @Excel(name = "状态")
    private String status;

    public void setBatchId(Long batchId)
    {
        this.batchId = batchId;
    }

    public Long getBatchId()
    {
        return batchId;
    }
    public void setBatchName(String batchName)
    {
        this.batchName = batchName;
    }

    public String getBatchName()
    {
        return batchName;
    }
    public void setFacilityId(Long facilityId)
    {
        this.facilityId = facilityId;
    }

    public Long getFacilityId()
    {
        return facilityId;
    }
    public void setBreedId(Long breedId)
    {
        this.breedId = breedId;
    }

    public Long getBreedId()
    {
        return breedId;
    }
    public void setInitialCount(Integer initialCount)
    {
        this.initialCount = initialCount;
    }

    public Integer getInitialCount()
    {
        return initialCount;
    }
    public void setCurrentCount(Integer currentCount)
    {
        this.currentCount = currentCount;
    }

    public Integer getCurrentCount()
    {
        return currentCount;
    }
    public void setStartTime(Date startTime)
    {
        this.startTime = startTime;
    }

    public Date getStartTime()
    {
        return startTime;
    }
    public void setExpectedOut(Date expectedOut)
    {
        this.expectedOut = expectedOut;
    }

    public Date getExpectedOut()
    {
        return expectedOut;
    }
    public void setBatchHead(Long batchHead)
    {
        this.batchHead = batchHead;
    }

    public Long getBatchHead()
    {
        return batchHead;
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
            .append("batchId", getBatchId())
            .append("batchName", getBatchName())
            .append("facilityId", getFacilityId())
            .append("breedId", getBreedId())
            .append("initialCount", getInitialCount())
            .append("currentCount", getCurrentCount())
            .append("startTime", getStartTime())
            .append("expectedOut", getExpectedOut())
            .append("batchHead", getBatchHead())
            .append("remark", getRemark())
            .append("status", getStatus())
            .append("createBy", getCreateBy())
            .append("createTime", getCreateTime())
            .append("updateBy", getUpdateBy())
            .append("updateTime", getUpdateTime())
            .toString();
    }
}
