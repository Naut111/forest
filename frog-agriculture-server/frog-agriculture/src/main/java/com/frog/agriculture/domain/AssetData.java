package com.frog.agriculture.domain;

import java.math.BigDecimal;
import java.util.Date;
import com.fasterxml.jackson.annotation.JsonFormat;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.core.domain.TenantEntity;

/**
 * 资产数据对象 asset_data
 */
public class AssetData extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long assetId;
    private Long projectId;
    private String projectName;
    private String itemCode;
    private String itemName;
    private String itemType;
    private BigDecimal currentAmount;
    private BigDecimal previousAmount;
    private BigDecimal yearAccumulated;
    private Long parentId;
    private Integer sortOrder;
    @JsonFormat(pattern = "yyyy-MM-dd")
    private Date reportDate;
    private String remark;
    private String delFlag;

    public void setAssetId(Long assetId) { this.assetId = assetId; }
    public Long getAssetId() { return assetId; }
    public void setProjectId(Long projectId) { this.projectId = projectId; }
    public Long getProjectId() { return projectId; }
    public void setProjectName(String projectName) { this.projectName = projectName; }
    public String getProjectName() { return projectName; }
    public void setItemCode(String itemCode) { this.itemCode = itemCode; }
    public String getItemCode() { return itemCode; }
    public void setItemName(String itemName) { this.itemName = itemName; }
    public String getItemName() { return itemName; }
    public void setItemType(String itemType) { this.itemType = itemType; }
    public String getItemType() { return itemType; }
    public void setCurrentAmount(BigDecimal currentAmount) { this.currentAmount = currentAmount; }
    public BigDecimal getCurrentAmount() { return currentAmount; }
    public void setPreviousAmount(BigDecimal previousAmount) { this.previousAmount = previousAmount; }
    public BigDecimal getPreviousAmount() { return previousAmount; }
    public void setYearAccumulated(BigDecimal yearAccumulated) { this.yearAccumulated = yearAccumulated; }
    public BigDecimal getYearAccumulated() { return yearAccumulated; }
    public void setParentId(Long parentId) { this.parentId = parentId; }
    public Long getParentId() { return parentId; }
    public void setSortOrder(Integer sortOrder) { this.sortOrder = sortOrder; }
    public Integer getSortOrder() { return sortOrder; }
    public void setReportDate(Date reportDate) { this.reportDate = reportDate; }
    public Date getReportDate() { return reportDate; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this,ToStringStyle.MULTI_LINE_STYLE)
            .append("assetId", getAssetId())
            .append("projectId", getProjectId())
            .append("projectName", getProjectName())
            .append("itemCode", getItemCode())
            .append("itemName", getItemName())
            .append("itemType", getItemType())
            .append("currentAmount", getCurrentAmount())
            .append("previousAmount", getPreviousAmount())
            .append("yearAccumulated", getYearAccumulated())
            .append("parentId", getParentId())
            .append("sortOrder", getSortOrder())
            .append("reportDate", getReportDate())
            .append("remark", getRemark())
            .append("companyId", getCompanyId())
            .append("delFlag", getDelFlag())
            .append("createBy", getCreateBy())
            .append("createTime", getCreateTime())
            .append("updateBy", getUpdateBy())
            .append("updateTime", getUpdateTime())
            .toString();
    }
}
