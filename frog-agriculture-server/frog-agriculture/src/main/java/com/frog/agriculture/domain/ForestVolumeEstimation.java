package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestVolumeEstimation extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long estimationId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "样地数量")
    private Integer sampleCount;

    @Excel(name = "平均树高（m）")
    private BigDecimal avgHeight;

    @Excel(name = "平均胸径（cm）")
    private BigDecimal avgDbh;

    @Excel(name = "林分密度（株/亩）")
    private Integer standDensity;

    @Excel(name = "亩蓄积量（m³/亩）")
    private BigDecimal volumePerMu;

    @Excel(name = "公顷蓄积量（m³/ha）")
    private BigDecimal volumePerHectare;

    @Excel(name = "总蓄积量（m³）")
    private BigDecimal totalVolume;

    @Excel(name = "年生长量（m³/亩）")
    private BigDecimal annualGrowth;

    @Excel(name = "生长率（%）")
    private BigDecimal growthRate;

    @Excel(name = "自然灾害名称")
    private String naturalDisasterName;

    @Excel(name = "灾害面积（亩）")
    private BigDecimal naturalDisasterArea;

    @Excel(name = "病害名称")
    private String diseaseName;

    @Excel(name = "病害面积（亩）")
    private BigDecimal diseaseArea;

    @Excel(name = "虫害名称")
    private String pestName;

    @Excel(name = "虫害面积（亩）")
    private BigDecimal pestArea;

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

    public void setEstimationId(Long estimationId) { this.estimationId = estimationId; }
    public Long getEstimationId() { return estimationId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setSampleCount(Integer sampleCount) { this.sampleCount = sampleCount; }
    public Integer getSampleCount() { return sampleCount; }
    public void setAvgHeight(BigDecimal avgHeight) { this.avgHeight = avgHeight; }
    public BigDecimal getAvgHeight() { return avgHeight; }
    public void setAvgDbh(BigDecimal avgDbh) { this.avgDbh = avgDbh; }
    public BigDecimal getAvgDbh() { return avgDbh; }
    public void setStandDensity(Integer standDensity) { this.standDensity = standDensity; }
    public Integer getStandDensity() { return standDensity; }
    public void setVolumePerMu(BigDecimal volumePerMu) { this.volumePerMu = volumePerMu; }
    public BigDecimal getVolumePerMu() { return volumePerMu; }
    public void setVolumePerHectare(BigDecimal volumePerHectare) { this.volumePerHectare = volumePerHectare; }
    public BigDecimal getVolumePerHectare() { return volumePerHectare; }
    public void setTotalVolume(BigDecimal totalVolume) { this.totalVolume = totalVolume; }
    public BigDecimal getTotalVolume() { return totalVolume; }
    public void setAnnualGrowth(BigDecimal annualGrowth) { this.annualGrowth = annualGrowth; }
    public BigDecimal getAnnualGrowth() { return annualGrowth; }
    public void setGrowthRate(BigDecimal growthRate) { this.growthRate = growthRate; }
    public BigDecimal getGrowthRate() { return growthRate; }
    public void setNaturalDisasterName(String naturalDisasterName) { this.naturalDisasterName = naturalDisasterName; }
    public String getNaturalDisasterName() { return naturalDisasterName; }
    public void setNaturalDisasterArea(BigDecimal naturalDisasterArea) { this.naturalDisasterArea = naturalDisasterArea; }
    public BigDecimal getNaturalDisasterArea() { return naturalDisasterArea; }
    public void setDiseaseName(String diseaseName) { this.diseaseName = diseaseName; }
    public String getDiseaseName() { return diseaseName; }
    public void setDiseaseArea(BigDecimal diseaseArea) { this.diseaseArea = diseaseArea; }
    public BigDecimal getDiseaseArea() { return diseaseArea; }
    public void setPestName(String pestName) { this.pestName = pestName; }
    public String getPestName() { return pestName; }
    public void setPestArea(BigDecimal pestArea) { this.pestArea = pestArea; }
    public BigDecimal getPestArea() { return pestArea; }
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
            .append("estimationId", getEstimationId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("sampleCount", getSampleCount())
            .append("avgHeight", getAvgHeight())
            .append("avgDbh", getAvgDbh())
            .append("standDensity", getStandDensity())
            .append("volumePerMu", getVolumePerMu())
            .append("volumePerHectare", getVolumePerHectare())
            .append("totalVolume", getTotalVolume())
            .append("annualGrowth", getAnnualGrowth())
            .append("growthRate", getGrowthRate())
            .append("naturalDisasterName", getNaturalDisasterName())
            .append("naturalDisasterArea", getNaturalDisasterArea())
            .append("diseaseName", getDiseaseName())
            .append("diseaseArea", getDiseaseArea())
            .append("pestName", getPestName())
            .append("pestArea", getPestArea())
            .append("surveyor", getSurveyor())
            .append("surveyDate", getSurveyDate())
            .append("remark", getRemark())
            .append("images", getImages())
            .append("delFlag", getDelFlag())
            .toString();
    }
}