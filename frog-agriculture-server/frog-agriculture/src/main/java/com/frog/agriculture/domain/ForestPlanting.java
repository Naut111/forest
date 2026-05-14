package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestPlanting extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long plantingId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "树种 ID")
    private Long speciesId;

    @Excel(name = "树种名称")
    private String speciesName;

    @Excel(name = "苗木类型")
    private String seedlingType;

    @Excel(name = "苗龄")
    private String seedlingAge;

    @Excel(name = "苗木数量")
    private Integer seedlingCount;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "栽植开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date plantingStartDate;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "栽植结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date plantingEndDate;

    @Excel(name = "栽植方式")
    private String plantingMethod;

    @Excel(name = "行距（m）")
    private BigDecimal rowSpacing;

    @Excel(name = "株距（m）")
    private BigDecimal plantSpacing;

    @Excel(name = "栽植密度（株/亩）")
    private Integer plantingDensity;

    @Excel(name = "作业人员")
    private String operatorName;

    @Excel(name = "联系电话")
    private String operatorPhone;

    @Excel(name = "监管人员")
    private String supervisorName;

    @Excel(name = "现场照片")
    private String plantingImages;

    @Excel(name = "实际面积（亩）")
    private BigDecimal actualArea;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setPlantingId(Long plantingId) { this.plantingId = plantingId; }
    public Long getPlantingId() { return plantingId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setSpeciesId(Long speciesId) { this.speciesId = speciesId; }
    public Long getSpeciesId() { return speciesId; }
    public void setSpeciesName(String speciesName) { this.speciesName = speciesName; }
    public String getSpeciesName() { return speciesName; }
    public void setSeedlingType(String seedlingType) { this.seedlingType = seedlingType; }
    public String getSeedlingType() { return seedlingType; }
    public void setSeedlingAge(String seedlingAge) { this.seedlingAge = seedlingAge; }
    public String getSeedlingAge() { return seedlingAge; }
    public void setSeedlingCount(Integer seedlingCount) { this.seedlingCount = seedlingCount; }
    public Integer getSeedlingCount() { return seedlingCount; }
    public void setPlantingStartDate(Date plantingStartDate) { this.plantingStartDate = plantingStartDate; }
    public Date getPlantingStartDate() { return plantingStartDate; }
    public void setPlantingEndDate(Date plantingEndDate) { this.plantingEndDate = plantingEndDate; }
    public Date getPlantingEndDate() { return plantingEndDate; }
    public void setPlantingMethod(String plantingMethod) { this.plantingMethod = plantingMethod; }
    public String getPlantingMethod() { return plantingMethod; }
    public void setRowSpacing(BigDecimal rowSpacing) { this.rowSpacing = rowSpacing; }
    public BigDecimal getRowSpacing() { return rowSpacing; }
    public void setPlantSpacing(BigDecimal plantSpacing) { this.plantSpacing = plantSpacing; }
    public BigDecimal getPlantSpacing() { return plantSpacing; }
    public void setPlantingDensity(Integer plantingDensity) { this.plantingDensity = plantingDensity; }
    public Integer getPlantingDensity() { return plantingDensity; }
    public void setOperatorName(String operatorName) { this.operatorName = operatorName; }
    public String getOperatorName() { return operatorName; }
    public void setOperatorPhone(String operatorPhone) { this.operatorPhone = operatorPhone; }
    public String getOperatorPhone() { return operatorPhone; }
    public void setSupervisorName(String supervisorName) { this.supervisorName = supervisorName; }
    public String getSupervisorName() { return supervisorName; }
    public void setPlantingImages(String plantingImages) { this.plantingImages = plantingImages; }
    public String getPlantingImages() { return plantingImages; }
    public void setActualArea(BigDecimal actualArea) { this.actualArea = actualArea; }
    public BigDecimal getActualArea() { return actualArea; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("plantingId", getPlantingId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("speciesId", getSpeciesId())
            .append("speciesName", getSpeciesName())
            .append("seedlingType", getSeedlingType())
            .append("seedlingAge", getSeedlingAge())
            .append("seedlingCount", getSeedlingCount())
            .append("plantingStartDate", getPlantingStartDate())
            .append("plantingEndDate", getPlantingEndDate())
            .append("plantingMethod", getPlantingMethod())
            .append("rowSpacing", getRowSpacing())
            .append("plantSpacing", getPlantSpacing())
            .append("plantingDensity", getPlantingDensity())
            .append("operatorName", getOperatorName())
            .append("operatorPhone", getOperatorPhone())
            .append("supervisorName", getSupervisorName())
            .append("plantingImages", getPlantingImages())
            .append("actualArea", getActualArea())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}