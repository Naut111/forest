package com.frog.forestry.domain;

import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 树种对象 forestry_tree_species
 *
 * @author frog
 * @date 2026-04-14
 */
public class TreeSpecies extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 树种ID */
    private Long speciesId;

    /** 树种名称 */
    @Excel(name = "树种名称")
    private String speciesName;

    /** 拉丁名 */
    @Excel(name = "拉丁名")
    private String latinName;

    /** 树种类型 */
    @Excel(name = "树种类型")
    private String speciesType;

    /** 生长周期（年） */
    @Excel(name = "生长周期")
    private Integer growthCycle;

    /** 适宜区域 */
    @Excel(name = "适宜区域")
    private String suitableArea;

    /** 描述 */
    @Excel(name = "描述")
    private String description;

    /** 图片地址 */
    @Excel(name = "图片地址")
    private String imgUrl;

    /** 状态 */
    @Excel(name = "状态")
    private String status;

    public void setSpeciesId(Long speciesId)
    {
        this.speciesId = speciesId;
    }

    public Long getSpeciesId()
    {
        return speciesId;
    }
    public void setSpeciesName(String speciesName)
    {
        this.speciesName = speciesName;
    }

    public String getSpeciesName()
    {
        return speciesName;
    }
    public void setLatinName(String latinName)
    {
        this.latinName = latinName;
    }

    public String getLatinName()
    {
        return latinName;
    }
    public void setSpeciesType(String speciesType)
    {
        this.speciesType = speciesType;
    }

    public String getSpeciesType()
    {
        return speciesType;
    }
    public void setGrowthCycle(Integer growthCycle)
    {
        this.growthCycle = growthCycle;
    }

    public Integer getGrowthCycle()
    {
        return growthCycle;
    }
    public void setSuitableArea(String suitableArea)
    {
        this.suitableArea = suitableArea;
    }

    public String getSuitableArea()
    {
        return suitableArea;
    }
    public void setDescription(String description)
    {
        this.description = description;
    }

    public String getDescription()
    {
        return description;
    }
    public void setImgUrl(String imgUrl)
    {
        this.imgUrl = imgUrl;
    }

    public String getImgUrl()
    {
        return imgUrl;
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
            .append("speciesId", getSpeciesId())
            .append("speciesName", getSpeciesName())
            .append("latinName", getLatinName())
            .append("speciesType", getSpeciesType())
            .append("growthCycle", getGrowthCycle())
            .append("suitableArea", getSuitableArea())
            .append("description", getDescription())
            .append("imgUrl", getImgUrl())
            .append("remark", getRemark())
            .append("status", getStatus())
            .append("createBy", getCreateBy())
            .append("createTime", getCreateTime())
            .append("updateBy", getUpdateBy())
            .append("updateTime", getUpdateTime())
            .toString();
    }
}
