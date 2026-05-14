package com.frog.system.service;

import java.util.List;
import com.frog.system.domain.SysCompany;

/**
 * 企业信息 服务层
 *
 * @author frog
 */
public interface ISysCompanyService
{
    /**
     * 查询企业信息集合
     *
     * @param company 企业信息
     * @return 企业信息集合
     */
    public List<SysCompany> selectCompanyList(SysCompany company);

    /**
     * 通过企业ID查询企业信息
     *
     * @param companyId 企业ID
     * @return 企业信息
     */
    public SysCompany selectCompanyById(Long companyId);

    /**
     * 新增企业信息
     *
     * @param company 企业信息
     * @return 结果
     */
    public int insertCompany(SysCompany company);

    /**
     * 修改企业信息
     *
     * @param company 企业信息
     * @return 结果
     */
    public int updateCompany(SysCompany company);

    /**
     * 批量删除企业信息
     *
     * @param companyIds 需要删除的企业ID
     * @return 结果
     */
    public int deleteCompanyByIds(Long[] companyIds);

    /**
     * 通过企业编码查询企业信息
     *
     * @param companyCode 企业编码
     * @return 企业信息
     */
    public SysCompany selectCompanyByCode(String companyCode);
}
