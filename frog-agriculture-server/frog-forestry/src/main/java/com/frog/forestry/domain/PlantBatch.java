package com.frog.forestry.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 种植批次对象 forestry_plant_batch
 *
 * @author frog
 * @date 2026-04-14
 */
public class PlantBatch extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 批次ID */
    private Long batchId;

    /** 林地ID */
    @Excel(name = "林地ID")
    private Long landId;

    /** 批次名称 */
    @Excel(name = "批次名称")
    private String batchName;

    /** 树种ID */
    @Excel(name = "树种ID")
    private Long treeSpeciesId;

    /** 种植面积 */
    @Excel(name = "种植面积")
    private BigDecimal plantArea;

    /** 种植密度 */
    @Excel(name = "种植密度")
    private Integer plantDensity;

    /** 开始时间 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "开始时间", width = 30, dateFormat = "yyyy-MM-dd")
    private Date startTime;

    /** 预计收获时间 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "预计收获时间", width = 30, dateFormat = "yyyy-MM-dd")
    private Date expectedHarvest;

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
    public void setLandId(Long landId)
    {
        this.landId = landId;
    }

    public Long getLandId()
    {
        return landId;
    }
    public void setBatchName(String batchName)
    {
        this.batchName = batchName;
    }

    public String getBatchName()
    {
        return batchName;
    }
    public void setTreeSpeciesId(Long treeSpeciesId)
    {
        this.treeSpeciesId = treeSpeciesId;
    }

    public Long getTreeSpeciesId()
    {
        return treeSpeciesId;
    }
    public void setPlantArea(BigDecimal plantArea)
    {
        this.plantArea = plantArea;
    }

    public BigDecimal getPlantArea()
    {
        return plantArea;
    }
    public void setPlantDensity(Integer plantDensity)
    {
        this.plantDensity = plantDensity;
    }

    public Integer getPlantDensity()
    {
        return plantDensity;
    }
    public void setStartTime(Date startTime)
    {
        this.startTime = startTime;
    }

    public Date getStartTime()
    {
        return startTime;
    }
    public void setExpectedHarvest(Date expectedHarvest)
    {
        this.expectedHarvest = expectedHarvest;
    }

    public Date getExpectedHarvest()
    {
        return expectedHarvest;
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
            .append("landId", getLandId())
            .append("batchName", getBatchName())
            .append("treeSpeciesId", getTreeSpeciesId())
            .append("plantArea", getPlantArea())
            .append("plantDensity", getPlantDensity())
            .append("startTime", getStartTime())
            .append("expectedHarvest", getExpectedHarvest())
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
