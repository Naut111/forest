package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestWeedingBrush extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long weedingId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "作业类型")
    private String weedingType;

    @Excel(name = "作业方式")
    private String weedingMethod;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date startDate;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date endDate;

    @Excel(name = "农资 ID")
    private Long materialId;

    @Excel(name = "除草剂名称")
    private String herbicideName;

    @Excel(name = "除草剂用量")
    private BigDecimal herbicideAmount;

    @Excel(name = "是否二次稀释")
    private String isDilution;

    @Excel(name = "喷施工具")
    private String sprayTool;

    @Excel(name = "用水量（斤/公顷）")
    private BigDecimal waterAmount;

    @Excel(name = "作业人员")
    private String operatorName;

    @Excel(name = "联系电话")
    private String operatorPhone;

    @Excel(name = "监管人员")
    private String supervisorName;

    @Excel(name = "现场照片")
    private String weedingImages;

    @Excel(name = "实际面积（亩）")
    private BigDecimal actualArea;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setWeedingId(Long weedingId) { this.weedingId = weedingId; }
    public Long getWeedingId() { return weedingId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setWeedingType(String weedingType) { this.weedingType = weedingType; }
    public String getWeedingType() { return weedingType; }
    public void setWeedingMethod(String weedingMethod) { this.weedingMethod = weedingMethod; }
    public String getWeedingMethod() { return weedingMethod; }
    public void setStartDate(Date startDate) { this.startDate = startDate; }
    public Date getStartDate() { return startDate; }
    public void setEndDate(Date endDate) { this.endDate = endDate; }
    public Date getEndDate() { return endDate; }
    public void setMaterialId(Long materialId) { this.materialId = materialId; }
    public Long getMaterialId() { return materialId; }
    public void setHerbicideName(String herbicideName) { this.herbicideName = herbicideName; }
    public String getHerbicideName() { return herbicideName; }
    public void setHerbicideAmount(BigDecimal herbicideAmount) { this.herbicideAmount = herbicideAmount; }
    public BigDecimal getHerbicideAmount() { return herbicideAmount; }
    public void setIsDilution(String isDilution) { this.isDilution = isDilution; }
    public String getIsDilution() { return isDilution; }
    public void setSprayTool(String sprayTool) { this.sprayTool = sprayTool; }
    public String getSprayTool() { return sprayTool; }
    public void setWaterAmount(BigDecimal waterAmount) { this.waterAmount = waterAmount; }
    public BigDecimal getWaterAmount() { return waterAmount; }
    public void setOperatorName(String operatorName) { this.operatorName = operatorName; }
    public String getOperatorName() { return operatorName; }
    public void setOperatorPhone(String operatorPhone) { this.operatorPhone = operatorPhone; }
    public String getOperatorPhone() { return operatorPhone; }
    public void setSupervisorName(String supervisorName) { this.supervisorName = supervisorName; }
    public String getSupervisorName() { return supervisorName; }
    public void setWeedingImages(String weedingImages) { this.weedingImages = weedingImages; }
    public String getWeedingImages() { return weedingImages; }
    public void setActualArea(BigDecimal actualArea) { this.actualArea = actualArea; }
    public BigDecimal getActualArea() { return actualArea; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("weedingId", getWeedingId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("weedingType", getWeedingType())
            .append("weedingMethod", getWeedingMethod())
            .append("startDate", getStartDate())
            .append("endDate", getEndDate())
            .append("materialId", getMaterialId())
            .append("herbicideName", getHerbicideName())
            .append("herbicideAmount", getHerbicideAmount())
            .append("isDilution", getIsDilution())
            .append("sprayTool", getSprayTool())
            .append("waterAmount", getWaterAmount())
            .append("operatorName", getOperatorName())
            .append("operatorPhone", getOperatorPhone())
            .append("supervisorName", getSupervisorName())
            .append("weedingImages", getWeedingImages())
            .append("actualArea", getActualArea())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}