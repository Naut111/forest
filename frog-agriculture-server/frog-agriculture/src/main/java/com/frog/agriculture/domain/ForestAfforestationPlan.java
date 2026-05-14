package com.frog.agriculture.domain;

import java.math.BigDecimal;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestAfforestationPlan extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long planId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "树种 ID")
    private Long speciesId;

    @Excel(name = "树种名称")
    private String speciesName;

    @Excel(name = "造林模式")
    private String afforestationMode;

    @Excel(name = "混交树种")
    private String mixedSpecies;

    @Excel(name = "混交比例")
    private String mixedRatio;

    @Excel(name = "设计密度（株/亩）")
    private Integer plantingDensity;

    @Excel(name = "设计行距（m）")
    private BigDecimal rowSpacing;

    @Excel(name = "设计株距（m）")
    private BigDecimal plantSpacing;

    @Excel(name = "计划造林年度")
    private Integer planYear;

    @Excel(name = "计划造林季节")
    private String planSeason;

    @Excel(name = "设计图纸")
    private String planImages;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setPlanId(Long planId) { this.planId = planId; }
    public Long getPlanId() { return planId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setSpeciesId(Long speciesId) { this.speciesId = speciesId; }
    public Long getSpeciesId() { return speciesId; }
    public void setSpeciesName(String speciesName) { this.speciesName = speciesName; }
    public String getSpeciesName() { return speciesName; }
    public void setAfforestationMode(String afforestationMode) { this.afforestationMode = afforestationMode; }
    public String getAfforestationMode() { return afforestationMode; }
    public void setMixedSpecies(String mixedSpecies) { this.mixedSpecies = mixedSpecies; }
    public String getMixedSpecies() { return mixedSpecies; }
    public void setMixedRatio(String mixedRatio) { this.mixedRatio = mixedRatio; }
    public String getMixedRatio() { return mixedRatio; }
    public void setPlantingDensity(Integer plantingDensity) { this.plantingDensity = plantingDensity; }
    public Integer getPlantingDensity() { return plantingDensity; }
    public void setRowSpacing(BigDecimal rowSpacing) { this.rowSpacing = rowSpacing; }
    public BigDecimal getRowSpacing() { return rowSpacing; }
    public void setPlantSpacing(BigDecimal plantSpacing) { this.plantSpacing = plantSpacing; }
    public BigDecimal getPlantSpacing() { return plantSpacing; }
    public void setPlanYear(Integer planYear) { this.planYear = planYear; }
    public Integer getPlanYear() { return planYear; }
    public void setPlanSeason(String planSeason) { this.planSeason = planSeason; }
    public String getPlanSeason() { return planSeason; }
    public void setPlanImages(String planImages) { this.planImages = planImages; }
    public String getPlanImages() { return planImages; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("planId", getPlanId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("speciesId", getSpeciesId())
            .append("speciesName", getSpeciesName())
            .append("afforestationMode", getAfforestationMode())
            .append("mixedSpecies", getMixedSpecies())
            .append("mixedRatio", getMixedRatio())
            .append("plantingDensity", getPlantingDensity())
            .append("rowSpacing", getRowSpacing())
            .append("plantSpacing", getPlantSpacing())
            .append("planYear", getPlanYear())
            .append("planSeason", getPlanSeason())
            .append("planImages", getPlanImages())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}