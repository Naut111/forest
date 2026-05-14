package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestSurvivalCheck extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long checkId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "样方数量")
    private Integer sampleCount;

    @Excel(name = "样方面积（㎡）")
    private BigDecimal sampleArea;

    @Excel(name = "总栽植株数")
    private Integer totalPlanted;

    @Excel(name = "成活株数")
    private Integer survivedCount;

    @Excel(name = "成活率（%）")
    private BigDecimal survivalRate;

    @Excel(name = "死亡原因分析")
    private String deathCause;

    @Excel(name = "是否需要补植")
    private String replantNeeded;

    @Excel(name = "建议补植株数")
    private Integer replantCount;

    @Excel(name = "调查人")
    private String surveyor;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "调查日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date surveyDate;

    @Excel(name = "备注")
    private String remark;

    @Excel(name = "图片")
    private String images;

    private String delFlag;

    public void setCheckId(Long checkId) { this.checkId = checkId; }
    public Long getCheckId() { return checkId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setSampleCount(Integer sampleCount) { this.sampleCount = sampleCount; }
    public Integer getSampleCount() { return sampleCount; }
    public void setSampleArea(BigDecimal sampleArea) { this.sampleArea = sampleArea; }
    public BigDecimal getSampleArea() { return sampleArea; }
    public void setTotalPlanted(Integer totalPlanted) { this.totalPlanted = totalPlanted; }
    public Integer getTotalPlanted() { return totalPlanted; }
    public void setSurvivedCount(Integer survivedCount) { this.survivedCount = survivedCount; }
    public Integer getSurvivedCount() { return survivedCount; }
    public void setSurvivalRate(BigDecimal survivalRate) { this.survivalRate = survivalRate; }
    public BigDecimal getSurvivalRate() { return survivalRate; }
    public void setDeathCause(String deathCause) { this.deathCause = deathCause; }
    public String getDeathCause() { return deathCause; }
    public void setReplantNeeded(String replantNeeded) { this.replantNeeded = replantNeeded; }
    public String getReplantNeeded() { return replantNeeded; }
    public void setReplantCount(Integer replantCount) { this.replantCount = replantCount; }
    public Integer getReplantCount() { return replantCount; }
    public void setSurveyor(String surveyor) { this.surveyor = surveyor; }
    public String getSurveyor() { return surveyor; }
    public void setSurveyDate(Date surveyDate) { this.surveyDate = surveyDate; }
    public Date getSurveyDate() { return surveyDate; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setImages(String images) { this.images = images; }
    public String getImages() { return images; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("checkId", getCheckId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("sampleCount", getSampleCount())
            .append("sampleArea", getSampleArea())
            .append("totalPlanted", getTotalPlanted())
            .append("survivedCount", getSurvivedCount())
            .append("survivalRate", getSurvivalRate())
            .append("deathCause", getDeathCause())
            .append("replantNeeded", getReplantNeeded())
            .append("replantCount", getReplantCount())
            .append("surveyor", getSurveyor())
            .append("surveyDate", getSurveyDate())
            .append("remark", getRemark())
            .append("images", getImages())
            .append("delFlag", getDelFlag())
            .toString();
    }
}