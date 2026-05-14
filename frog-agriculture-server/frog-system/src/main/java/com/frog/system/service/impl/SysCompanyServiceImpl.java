package com.frog.system.service.impl;

import java.util.List;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.system.domain.SysCompany;
import com.frog.system.mapper.SysCompanyMapper;
import com.frog.system.service.ISysCompanyService;

/**
 * 企业信息 服务层处理
 *
 * @author frog
 */
@Service
public class SysCompanyServiceImpl implements ISysCompanyService
{
    @Autowired
    private SysCompanyMapper companyMapper;

    /**
     * 查询企业信息集合
     *
     * @param company 企业信息
     * @return 企业信息集合
     */
    @Override
    public List<SysCompany> selectCompanyList(SysCompany company)
    {
        return companyMapper.selectCompanyList(company);
    }

    /**
     * 通过企业ID查询企业信息
     *
     * @param companyId 企业ID
     * @return 企业信息
     */
    @Override
    public SysCompany selectCompanyById(Long companyId)
    {
        return companyMapper.selectCompanyById(companyId);
    }

    /**
     * 新增企业信息
     *
     * @param company 企业信息
     * @return 结果
     */
    @Override
    public int insertCompany(SysCompany company)
    {
        return companyMapper.insertCompany(company);
    }

    /**
     * 修改企业信息
     *
     * @param company 企业信息
     * @return 结果
     */
    @Override
    public int updateCompany(SysCompany company)
    {
        return companyMapper.updateCompany(company);
    }

    /**
     * 批量删除企业信息
     *
     * @param companyIds 需要删除的企业ID
     * @return 结果
     */
    @Override
    public int deleteCompanyByIds(Long[] companyIds)
    {
        return companyMapper.deleteCompanyByIds(companyIds);
    }

    /**
     * 通过企业编码查询企业信息
     *
     * @param companyCode 企业编码
     * @return 企业信息
     */
    @Override
    public SysCompany selectCompanyByCode(String companyCode)
    {
        return companyMapper.selectCompanyByCode(companyCode);
    }
}
