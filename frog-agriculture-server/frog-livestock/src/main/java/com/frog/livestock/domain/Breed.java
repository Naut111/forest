package com.frog.livestock.domain;

import java.math.BigDecimal;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

/**
 * 品种对象 livestock_breed
 *
 * @author frog
 * @date 2026-04-14
 */
public class Breed extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    /** 品种ID */
    private Long breedId;

    /** 品种名称 */
    @Excel(name = "品种名称")
    private String breedName;

    /** 动物类型 */
    @Excel(name = "动物类型")
    private String animalType;

    /** 品种产地 */
    @Excel(name = "品种产地")
    private String breedOrigin;

    /** 生长周期 */
    @Excel(name = "生长周期")
    private Integer growthCycle;

    /** 平均体重 */
    @Excel(name = "平均体重")
    private BigDecimal avgWeight;

    /** 料肉比 */
    @Excel(name = "料肉比")
    private BigDecimal feedRatio;

    /** 描述 */
    @Excel(name = "描述")
    private String description;

    /** 图片地址 */
    @Excel(name = "图片地址")
    private String imgUrl;

    /** 状态 */
    @Excel(name = "状态")
    private String status;

    public void setBreedId(Long breedId)
    {
        this.breedId = breedId;
    }

    public Long getBreedId()
    {
        return breedId;
    }
    public void setBreedName(String breedName)
    {
        this.breedName = breedName;
    }

    public String getBreedName()
    {
        return breedName;
    }
    public void setAnimalType(String animalType)
    {
        this.animalType = animalType;
    }

    public String getAnimalType()
    {
        return animalType;
    }
    public void setBreedOrigin(String breedOrigin)
    {
        this.breedOrigin = breedOrigin;
    }

    public String getBreedOrigin()
    {
        return breedOrigin;
    }
    public void setGrowthCycle(Integer growthCycle)
    {
        this.growthCycle = growthCycle;
    }

    public Integer getGrowthCycle()
    {
        return growthCycle;
    }
    public void setAvgWeight(BigDecimal avgWeight)
    {
        this.avgWeight = avgWeight;
    }

    public BigDecimal getAvgWeight()
    {
        return avgWeight;
    }
    public void setFeedRatio(BigDecimal feedRatio)
    {
        this.feedRatio = feedRatio;
    }

    public BigDecimal getFeedRatio()
    {
        return feedRatio;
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
            .append("breedId", getBreedId())
            .append("breedName", getBreedName())
            .append("animalType", getAnimalType())
            .append("breedOrigin", getBreedOrigin())
            .append("growthCycle", getGrowthCycle())
            .append("avgWeight", getAvgWeight())
            .append("feedRatio", getFeedRatio())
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
