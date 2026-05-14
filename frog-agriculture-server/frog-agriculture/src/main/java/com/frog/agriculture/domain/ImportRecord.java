package com.frog.agriculture.domain;

import java.util.Date;
import com.frog.common.annotation.Excel;
import com.frog.common.core.domain.BaseEntity;

/**
 * 数据导入记录对象 agriculture_import_record
 * 
 * @author frog
 */
public class ImportRecord extends BaseEntity
{
    private static final long serialVersionUID = 1L;

    /** 导入记录ID */
    private Long id;

    /** 文件名 */
    @Excel(name = "文件名")
    private String fileName;

    /** 文件类型 */
    @Excel(name = "文件类型")
    private String fileType;

    /** 文件大小 */
    @Excel(name = "文件大小")
    private Long fileSize;

    /** 目标表 */
    @Excel(name = "目标表")
    private String targetTable;

    /** 总行数 */
    @Excel(name = "总行数")
    private Integer totalRows;

    /** 成功行数 */
    @Excel(name = "成功行数")
    private Integer successRows;

    /** 失败行数 */
    @Excel(name = "失败行数")
    private Integer failedRows;

    /** 状态：SUCCESS/PARTIAL/FAILED */
    @Excel(name = "状态")
    private String status;

    /** 错误日志 */
    private String errorLog;

    /** 操作人 */
    private String createBy;

    /** 导入时间 */
    private Date createTime;

    public void setId(Long id) 
    {
        this.id = id;
    }

    public Long getId() 
    {
        return id;
    }

    public void setFileName(String fileName) 
    {
        this.fileName = fileName;
    }

    public String getFileName() 
    {
        return fileName;
    }

    public void setFileType(String fileType) 
    {
        this.fileType = fileType;
    }

    public String getFileType() 
    {
        return fileType;
    }

    public void setFileSize(Long fileSize) 
    {
        this.fileSize = fileSize;
    }

    public Long getFileSize() 
    {
        return fileSize;
    }

    public void setTargetTable(String targetTable) 
    {
        this.targetTable = targetTable;
    }

    public String getTargetTable() 
    {
        return targetTable;
    }

    public void setTotalRows(Integer totalRows) 
    {
        this.totalRows = totalRows;
    }

    public Integer getTotalRows() 
    {
        return totalRows;
    }

    public void setSuccessRows(Integer successRows) 
    {
        this.successRows = successRows;
    }

    public Integer getSuccessRows() 
    {
        return successRows;
    }

    public void setFailedRows(Integer failedRows) 
    {
        this.failedRows = failedRows;
    }

    public Integer getFailedRows() 
    {
        return failedRows;
    }

    public void setStatus(String status) 
    {
        this.status = status;
    }

    public String getStatus() 
    {
        return status;
    }

    public void setErrorLog(String errorLog) 
    {
        this.errorLog = errorLog;
    }

    public String getErrorLog() 
    {
        return errorLog;
    }

    @Override
    public void setCreateBy(String createBy) 
    {
        this.createBy = createBy;
    }

    @Override
    public String getCreateBy() 
    {
        return createBy;
    }

    @Override
    public void setCreateTime(Date createTime) 
    {
        this.createTime = createTime;
    }

    @Override
    public Date getCreateTime() 
    {
        return createTime;
    }
}
