package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.TenantEntity;

public class ForestPestControl extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long controlId;

    @Excel(name = "林地 ID")
    private Long landId;

    @Excel(name = "林地名称")
    private String landName;

    @Excel(name = "病虫害类型")
    private String pestType;

    @Excel(name = "病虫害名称")
    private String pestName;

    @Excel(name = "危害程度")
    private String damageLevel;

    @Excel(name = "受害面积（亩）")
    private BigDecimal damageArea;

    @Excel(name = "防治方式")
    private String controlMethod;

    @Excel(name = "第几次防治")
    private Integer controlTimes;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "作业开始日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date operationDateStart;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Excel(name = "作业结束日期", width = 30, dateFormat = "yyyy-MM-dd")
    private Date operationDateEnd;

    @Excel(name = "药剂 ID")
    private Long materialId;

    @Excel(name = "药剂名称")
    private String pesticideName;

    @Excel(name = "药剂用量")
    private BigDecimal pesticideAmount;

    @Excel(name = "是否二次稀释")
    private String isDilution;

    @Excel(name = "稀释照片")
    private String dilutionImages;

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
    private String controlImages;

    @Excel(name = "实际防治面积（亩）")
    private BigDecimal actualArea;

    @Excel(name = "备注")
    private String remark;

    private String delFlag;

    public void setControlId(Long controlId) { this.controlId = controlId; }
    public Long getControlId() { return controlId; }
    public void setLandId(Long landId) { this.landId = landId; }
    public Long getLandId() { return landId; }
    public void setLandName(String landName) { this.landName = landName; }
    public String getLandName() { return landName; }
    public void setPestType(String pestType) { this.pestType = pestType; }
    public String getPestType() { return pestType; }
    public void setPestName(String pestName) { this.pestName = pestName; }
    public String getPestName() { return pestName; }
    public void setDamageLevel(String damageLevel) { this.damageLevel = damageLevel; }
    public String getDamageLevel() { return damageLevel; }
    public void setDamageArea(BigDecimal damageArea) { this.damageArea = damageArea; }
    public BigDecimal getDamageArea() { return damageArea; }
    public void setControlMethod(String controlMethod) { this.controlMethod = controlMethod; }
    public String getControlMethod() { return controlMethod; }
    public void setControlTimes(Integer controlTimes) { this.controlTimes = controlTimes; }
    public Integer getControlTimes() { return controlTimes; }
    public void setOperationDateStart(Date operationDateStart) { this.operationDateStart = operationDateStart; }
    public Date getOperationDateStart() { return operationDateStart; }
    public void setOperationDateEnd(Date operationDateEnd) { this.operationDateEnd = operationDateEnd; }
    public Date getOperationDateEnd() { return operationDateEnd; }
    public void setMaterialId(Long materialId) { this.materialId = materialId; }
    public Long getMaterialId() { return materialId; }
    public void setPesticideName(String pesticideName) { this.pesticideName = pesticideName; }
    public String getPesticideName() { return pesticideName; }
    public void setPesticideAmount(BigDecimal pesticideAmount) { this.pesticideAmount = pesticideAmount; }
    public BigDecimal getPesticideAmount() { return pesticideAmount; }
    public void setIsDilution(String isDilution) { this.isDilution = isDilution; }
    public String getIsDilution() { return isDilution; }
    public void setDilutionImages(String dilutionImages) { this.dilutionImages = dilutionImages; }
    public String getDilutionImages() { return dilutionImages; }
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
    public void setControlImages(String controlImages) { this.controlImages = controlImages; }
    public String getControlImages() { return controlImages; }
    public void setActualArea(BigDecimal actualArea) { this.actualArea = actualArea; }
    public BigDecimal getActualArea() { return actualArea; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this, ToStringStyle.MULTI_LINE_STYLE)
            .append("controlId", getControlId())
            .append("landId", getLandId())
            .append("landName", getLandName())
            .append("pestType", getPestType())
            .append("pestName", getPestName())
            .append("damageLevel", getDamageLevel())
            .append("damageArea", getDamageArea())
            .append("controlMethod", getControlMethod())
            .append("controlTimes", getControlTimes())
            .append("operationDateStart", getOperationDateStart())
            .append("operationDateEnd", getOperationDateEnd())
            .append("materialId", getMaterialId())
            .append("pesticideName", getPesticideName())
            .append("pesticideAmount", getPesticideAmount())
            .append("isDilution", getIsDilution())
            .append("dilutionImages", getDilutionImages())
            .append("sprayTool", getSprayTool())
            .append("waterAmount", getWaterAmount())
            .append("operatorName", getOperatorName())
            .append("operatorPhone", getOperatorPhone())
            .append("supervisorName", getSupervisorName())
            .append("controlImages", getControlImages())
            .append("actualArea", getActualArea())
            .append("remark", getRemark())
            .append("delFlag", getDelFlag())
            .toString();
    }
}