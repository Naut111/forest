package com.frog.system.service.impl;

import java.util.List;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.system.domain.SysProject;
import com.frog.system.mapper.SysProjectMapper;
import com.frog.system.service.ISysProjectService;

/**
 * 项目信息 服务层处理
 *
 * @author frog
 */
@Service
public class SysProjectServiceImpl implements ISysProjectService
{
    @Autowired
    private SysProjectMapper projectMapper;

    /**
     * 查询项目信息集合
     *
     * @param project 项目信息
     * @return 项目信息集合
     */
    @Override
    public List<SysProject> selectProjectList(SysProject project)
    {
        return projectMapper.selectProjectList(project);
    }

    /**
     * 通过项目ID查询项目信息
     *
     * @param projectId 项目ID
     * @return 项目信息
     */
    @Override
    public SysProject selectProjectById(Long projectId)
    {
        return projectMapper.selectProjectById(projectId);
    }

    /**
     * 新增项目信息
     *
     * @param project 项目信息
     * @return 结果
     */
    @Override
    public int insertProject(SysProject project)
    {
        return projectMapper.insertProject(project);
    }

    /**
     * 修改项目信息
     *
     * @param project 项目信息
     * @return 结果
     */
    @Override
    public int updateProject(SysProject project)
    {
        return projectMapper.updateProject(project);
    }

    /**
     * 批量删除项目信息
     *
     * @param projectIds 需要删除的项目ID
     * @return 结果
     */
    @Override
    public int deleteProjectByIds(Long[] projectIds)
    {
        return projectMapper.deleteProjectByIds(projectIds);
    }

    /**
     * 通过企业ID查询项目列表
     *
     * @param companyId 企业ID
     * @return 项目信息集合
     */
    @Override
    public List<SysProject> selectProjectsByCompanyId(Long companyId)
    {
        return projectMapper.selectProjectsByCompanyId(companyId);
    }
}
