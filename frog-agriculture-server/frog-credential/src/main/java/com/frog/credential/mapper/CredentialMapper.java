package com.frog.credential.mapper;

import java.util.List;
import com.frog.credential.domain.Credential;
import org.apache.ibatis.annotations.Param;

/**
 * 凭证Mapper接口
 *
 * @author frog
 * @date 2024-01-01
 */
public interface CredentialMapper
{
    /**
     * 查询凭证列表
     *
     * @param credential 凭证
     * @return 凭证集合
     */
    public List<Credential> selectCredentialList(Credential credential);

    /**
     * 查询凭证
     *
     * @param credentialId 凭证主键
     * @return 凭证
     */
    public Credential selectCredentialById(Long credentialId);

    /**
     * 新增凭证
     *
     * @param credential 凭证
     * @return 结果
     */
    public int insertCredential(Credential credential);

    /**
     * 修改凭证
     *
     * @param credential 凭证
     * @return 结果
     */
    public int updateCredential(Credential credential);

    /**
     * 批量删除凭证
     *
     * @param credentialIds 需要删除的数据主键集合
     * @return 结果
     */
    public int deleteCredentialByIds(Long[] credentialIds);

    /**
     * 根据业务实体查询凭证
     *
     * @param entityType 实体类型
     * @param entityId 实体ID
     * @return 凭证集合
     */
    public List<Credential> selectCredentialsByEntity(@Param("entityType") String entityType, @Param("entityId") Long entityId);
}
