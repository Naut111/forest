package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestTimberScaling extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long scalingId;

    @Excel(name = "采伐记录 ID")
    private Long harvestId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "树种")
    private String speciesName;

    @Excel(name = "材种等级")
    private String logGrade;

    @Excel(name = "材长（m）")
    private BigDecimal logLength;

    @Excel(name = "检尺径（cm）")
    private BigDecimal logDiameter;

    @Excel(name = "根数")
    private Integer logCount;

    @Excel(name = "单根材积（m³）")
    private BigDecimal logVolume;

    @Excel(name = "总材积（m³）")
    private BigDecimal totalVolume;

    @Excel(name = "用途")
    private String usage;

    @Excel(name = "检尺人")
    private String surveyor;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "检尺日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date surveyDate;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setScalingId(Long scalingId) { this.scalingId = scalingId; }
    public Long getScalingId() { return scalingId; }
    public void setHarvestId(Long harvestId) { this.harvestId = harvestId; }
    public Long getHarvestId() { return harvestId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setSpeciesName(String speciesName) { this.speciesName = speciesName; }
    public String getSpeciesName() { return speciesName; }
    public void setLogGrade(String logGrade) { this.logGrade = logGrade; }
    public String getLogGrade() { return logGrade; }
    public void setLogLength(BigDecimal logLength) { this.logLength = logLength; }
    public BigDecimal getLogLength() { return logLength; }
    public void setLogDiameter(BigDecimal logDiameter) { this.logDiameter = logDiameter; }
    public BigDecimal getLogDiameter() { return logDiameter; }
    public void setLogCount(Integer logCount) { this.logCount = logCount; }
    public Integer getLogCount() { return logCount; }
    public void setLogVolume(BigDecimal logVolume) { this.logVolume = logVolume; }
    public BigDecimal getLogVolume() { return logVolume; }
    public void setTotalVolume(BigDecimal totalVolume) { this.totalVolume = totalVolume; }
    public BigDecimal getTotalVolume() { return totalVolume; }
    public void setUsage(String usage) { this.usage = usage; }
    public String getUsage() { return usage; }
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
            .append("scalingId", getScalingId())
            .append("harvestId", getHarvestId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("speciesName", getSpeciesName())
            .append("logGrade", getLogGrade())
            .append("logLength", getLogLength())
            .append("logDiameter", getLogDiameter())
            .append("logCount", getLogCount())
            .append("logVolume", getLogVolume())
            .append("totalVolume", getTotalVolume())
            .append("usage", getUsage())
            .append("surveyor", getSurveyor())
            .append("surveyDate", getSurveyDate())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}