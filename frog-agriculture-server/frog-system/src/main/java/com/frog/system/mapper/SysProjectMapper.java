package com.frog.system.mapper;

import java.util.List;
import com.frog.system.domain.SysProject;

/**
 * 项目信息 数据层
 *
 * @author frog
 */
public interface SysProjectMapper
{
    /**
     * 查询项目信息集合
     *
     * @param project 项目信息
     * @return 项目信息集合
     */
    public List<SysProject> selectProjectList(SysProject project);

    /**
     * 通过项目ID查询项目信息
     *
     * @param projectId 项目ID
     * @return 项目信息
     */
    public SysProject selectProjectById(Long projectId);

    /**
     * 新增项目信息
     *
     * @param project 项目信息
     * @return 结果
     */
    public int insertProject(SysProject project);

    /**
     * 修改项目信息
     *
     * @param project 项目信息
     * @return 结果
     */
    public int updateProject(SysProject project);

    /**
     * 批量删除项目信息
     *
     * @param projectIds 需要删除的项目ID
     * @return 结果
     */
    public int deleteProjectByIds(Long[] projectIds);

    /**
     * 通过企业ID查询项目列表
     *
     * @param companyId 企业ID
     * @return 项目信息集合
     */
    public List<SysProject> selectProjectsByCompanyId(Long companyId);
}
