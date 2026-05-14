package com.frog.forestry.domain;

import java.math.BigDecimal;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 林地对象 forestry_forest_land
 *
 * @author frog
 * @date 2026-04-14
 */
public class ForestLand extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 林地ID */
    private Long landId;

    /** 林地名称 */
    @Excel(name = "林地名称")
    private String landName;

    /** 林地类型 */
    @Excel(name = "林地类型")
    private String landType;

    /** 林地面积 */
    @Excel(name = "林地面积")
    private BigDecimal landArea;

    /** 树种 */
    @Excel(name = "树种")
    private String treeSpecies;

    /** 地块路径 */
    @Excel(name = "地块路径")
    private String landPath;

    /** 边框颜色 */
    @Excel(name = "边框颜色")
    private String strokeColor;

    /** 边框透明度 */
    @Excel(name = "边框透明度")
    private BigDecimal strokeOpacity;

    /** 填充颜色 */
    @Excel(name = "填充颜色")
    private String fillColor;

    /** 填充透明度 */
    @Excel(name = "填充透明度")
    private BigDecimal fillOpacity;

    /** 海拔 */
    @Excel(name = "海拔")
    private Integer elevation;

    /** 坡度 */
    @Excel(name = "坡度")
    private BigDecimal slope;

    /** 当前批次 */
    @Excel(name = "当前批次")
    private Long currentBatch;

    /** 状态 */
    @Excel(name = "状态")
    private String status;

    /** 删除标志（0代表存在 2代表删除） */
    private String delFlag;

    public void setLandId(Long landId)
    {
        this.landId = landId;
    }

    public Long getLandId()
    {
        return landId;
    }
    public void setLandName(String landName)
    {
        this.landName = landName;
    }

    public String getLandName()
    {
        return landName;
    }
    public void setLandType(String landType)
    {
        this.landType = landType;
    }

    public String getLandType()
    {
        return landType;
    }
    public void setLandArea(BigDecimal landArea)
    {
        this.landArea = landArea;
    }

    public BigDecimal getLandArea()
    {
        return landArea;
    }
    public void setTreeSpecies(String treeSpecies)
    {
        this.treeSpecies = treeSpecies;
    }

    public String getTreeSpecies()
    {
        return treeSpecies;
    }
    public void setLandPath(String landPath)
    {
        this.landPath = landPath;
    }

    public String getLandPath()
    {
        return landPath;
    }
    public void setStrokeColor(String strokeColor)
    {
        this.strokeColor = strokeColor;
    }

    public String getStrokeColor()
    {
        return strokeColor;
    }
    public void setStrokeOpacity(BigDecimal strokeOpacity)
    {
        this.strokeOpacity = strokeOpacity;
    }

    public BigDecimal getStrokeOpacity()
    {
        return strokeOpacity;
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
    public void setElevation(Integer elevation)
    {
        this.elevation = elevation;
    }

    public Integer getElevation()
    {
        return elevation;
    }
    public void setSlope(BigDecimal slope)
    {
        this.slope = slope;
    }

    public BigDecimal getSlope()
    {
        return slope;
    }
    public void setCurrentBatch(Long currentBatch)
    {
        this.currentBatch = currentBatch;
    }

    public Long getCurrentBatch()
    {
        return currentBatch;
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
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("landType", getLandType())
            .append("landArea", getLandArea())
            .append("treeSpecies", getTreeSpecies())
            .append("landPath", getLandPath())
            .append("strokeColor", getStrokeColor())
            .append("strokeOpacity", getStrokeOpacity())
            .append("fillColor", getFillColor())
            .append("fillOpacity", getFillOpacity())
            .append("elevation", getElevation())
            .append("slope", getSlope())
            .append("currentBatch", getCurrentBatch())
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
