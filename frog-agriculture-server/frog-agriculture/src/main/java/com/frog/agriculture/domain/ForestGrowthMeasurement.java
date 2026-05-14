package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestGrowthMeasurement extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long measurementId;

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

    @Excel(name = "平均冠幅（m）")
    private BigDecimal avgCrownWidth;

    @Excel(name = "树高年生长量（m）")
    private BigDecimal heightGrowth;

    @Excel(name = "胸径年生长量（cm）")
    private BigDecimal dbhGrowth;

    @Excel(name = "病虫害情况")
    private String pestDiseaseStatus;

    @Excel(name = "病虫害照片")
    private String pestDiseaseImages;

    @Excel(name = "杂草灌木情况")
    private String weedStatus;

    @Excel(name = "杂草照片")
    private String weedImages;

    @Excel(name = "自然灾害")
    private String naturalDisaster;

    @Excel(name = "调查人")
    private String surveyor;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "调查日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date surveyDate;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setMeasurementId(Long measurementId) { this.measurementId = measurementId; }
    public Long getMeasurementId() { return measurementId; }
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
    public void setAvgCrownWidth(BigDecimal avgCrownWidth) { this.avgCrownWidth = avgCrownWidth; }
    public BigDecimal getAvgCrownWidth() { return avgCrownWidth; }
    public void setHeightGrowth(BigDecimal heightGrowth) { this.heightGrowth = heightGrowth; }
    public BigDecimal getHeightGrowth() { return heightGrowth; }
    public void setDbhGrowth(BigDecimal dbhGrowth) { this.dbhGrowth = dbhGrowth; }
    public BigDecimal getDbhGrowth() { return dbhGrowth; }
    public void setPestDiseaseStatus(String pestDiseaseStatus) { this.pestDiseaseStatus = pestDiseaseStatus; }
    public String getPestDiseaseStatus() { return pestDiseaseStatus; }
    public void setPestDiseaseImages(String pestDiseaseImages) { this.pestDiseaseImages = pestDiseaseImages; }
    public String getPestDiseaseImages() { return pestDiseaseImages; }
    public void setWeedStatus(String weedStatus) { this.weedStatus = weedStatus; }
    public String getWeedStatus() { return weedStatus; }
    public void setWeedImages(String weedImages) { this.weedImages = weedImages; }
    public String getWeedImages() { return weedImages; }
    public void setNaturalDisaster(String naturalDisaster) { this.naturalDisaster = naturalDisaster; }
    public String getNaturalDisaster() { return naturalDisaster; }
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
            .append("measurementId", getMeasurementId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("sampleCount", getSampleCount())
            .append("avgHeight", getAvgHeight())
            .append("avgDbh", getAvgDbh())
            .append("avgCrownWidth", getAvgCrownWidth())
            .append("heightGrowth", getHeightGrowth())
            .append("dbhGrowth", getDbhGrowth())
            .append("pestDiseaseStatus", getPestDiseaseStatus())
            .append("pestDiseaseImages", getPestDiseaseImages())
            .append("weedStatus", getWeedStatus())
            .append("weedImages", getWeedImages())
            .append("naturalDisaster", getNaturalDisaster())
            .append("surveyor", getSurveyor())
            .append("surveyDate", getSurveyDate())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}