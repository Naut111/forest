package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestCanopySurvey extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long surveyId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "样地数量")
    private Integer sampleCount;

    @Excel(name = "郁闭度")
    private BigDecimal canopyDensity;

    @Excel(name = "郁闭度等级")
    private String canopyDensityLevel;

    @Excel(name = "林下植被情况")
    private String understoryVegetation;

    @Excel(name = "天然更新情况")
    private String naturalRegeneration;

    @Excel(name = "林分结构")
    private String standStructure;

    @Excel(name = "调查人")
    private String surveyor;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "调查日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date surveyDate;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setSurveyId(Long surveyId) { this.surveyId = surveyId; }
    public Long getSurveyId() { return surveyId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setSampleCount(Integer sampleCount) { this.sampleCount = sampleCount; }
    public Integer getSampleCount() { return sampleCount; }
    public void setCanopyDensity(BigDecimal canopyDensity) { this.canopyDensity = canopyDensity; }
    public BigDecimal getCanopyDensity() { return canopyDensity; }
    public void setCanopyDensityLevel(String canopyDensityLevel) { this.canopyDensityLevel = canopyDensityLevel; }
    public String getCanopyDensityLevel() { return canopyDensityLevel; }
    public void setUnderstoryVegetation(String understoryVegetation) { this.understoryVegetation = understoryVegetation; }
    public String getUnderstoryVegetation() { return understoryVegetation; }
    public void setNaturalRegeneration(String naturalRegeneration) { this.naturalRegeneration = naturalRegeneration; }
    public String getNaturalRegeneration() { return naturalRegeneration; }
    public void setStandStructure(String standStructure) { this.standStructure = standStructure; }
    public String getStandStructure() { return standStructure; }
    public void setSurveyor(String surveyor) { this.surveyor = surveyor; }
    public String getSurveyor() { return surveyor; }
    public void setSurveyDate(Date surveyDate) { this.surveyDate = surveyDate; }
    public Date getSurveyDate() { return surveyDate; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("surveyId", getSurveyId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("sampleCount", getSampleCount())
            .append("canopyDensity", getCanopyDensity())
            .append("canopyDensityLevel", getCanopyDensityLevel())
            .append("understoryVegetation", getUnderstoryVegetation())
            .append("naturalRegeneration", getNaturalRegeneration())
            .append("standStructure", getStandStructure())
            .append("surveyor", getSurveyor())
            .append("surveyDate", getSurveyDate())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}