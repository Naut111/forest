package com.frog.credential.mapper;

import java.util.List;
import com.frog.credential.domain.CredentialChain;
import org.apache.ibatis.annotations.Param;

/**
 * 凭证链Mapper接口
 *
 * @author frog
 * @date 2024-01-01
 */
public interface CredentialChainMapper
{
    /**
     * 根据项目查询凭证链
     *
     * @param companyId 企业ID
     * @param projectId 项目ID
     * @return 凭证链集合
     */
    public List<CredentialChain> selectChainByProject(@Param("companyId") Long companyId, @Param("projectId") Long projectId);

    /**
     * 新增凭证链节点
     *
     * @param credentialChain 凭证链节点
     * @return 结果
     */
    public int insertChainNode(CredentialChain credentialChain);

    /**
     * 查询链中最新节点
     *
     * @param companyId 企业ID
     * @param projectId 项目ID
     * @return 最新凭证链节点
     */
    public CredentialChain selectLatestInChain(@Param("companyId") Long companyId, @Param("projectId") Long projectId);
}
