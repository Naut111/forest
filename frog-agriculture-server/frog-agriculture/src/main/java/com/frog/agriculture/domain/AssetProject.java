package com.frog.agriculture.domain;

import java.util.Date;
import org.apache.commons.lang3.builder.ToStringBuilder;
import org.apache.commons.lang3.builder.ToStringStyle;
import com.frog.common.core.domain.TenantEntity;

/**
 * 资产项目对象 asset_project
 */
public class AssetProject extends TenantEntity
{
    private static final long serialVersionUID = 1L;

    private Long projectId;
    private String projectCode;
    private String projectName;
    private String projectType;
    private Long parentId;
    private Integer sortOrder;
    private String status;
    private String remark;
    private String delFlag;

    public void setProjectId(Long projectId) { this.projectId = projectId; }
    public Long getProjectId() { return projectId; }
    public void setProjectCode(String projectCode) { this.projectCode = projectCode; }
    public String getProjectCode() { return projectCode; }
    public void setProjectName(String projectName) { this.projectName = projectName; }
    public String getProjectName() { return projectName; }
    public void setProjectType(String projectType) { this.projectType = projectType; }
    public String getProjectType() { return projectType; }
    public void setParentId(Long parentId) { this.parentId = parentId; }
    public Long getParentId() { return parentId; }
    public void setSortOrder(Integer sortOrder) { this.sortOrder = sortOrder; }
    public Integer getSortOrder() { return sortOrder; }
    public void setStatus(String status) { this.status = status; }
    public String getStatus() { return status; }
    public void setRemark(String remark) { this.remark = remark; }
    public String getRemark() { return remark; }
    public void setDelFlag(String delFlag) { this.delFlag = delFlag; }
    public String getDelFlag() { return delFlag; }

    @Override
    public String toString() {
        return new ToStringBuilder(this,ToStringStyle.MULTI_LINE_STYLE)
            .append("projectId", getProjectId())
            .append("projectCode", getProjectCode())
            .append("projectName", getProjectName())
            .append("projectType", getProjectType())
            .append("parentId", getParentId())
            .append("sortOrder", getSortOrder())
            .append("status", getStatus())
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
