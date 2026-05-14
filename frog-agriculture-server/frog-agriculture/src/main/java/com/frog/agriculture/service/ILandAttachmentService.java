package com.frog.agriculture.service;

import com.frog.agriculture.domain.LandAttachment;
import java.util.List;

/**
 * 地块附件 Service 接口
 * 
 * @author nealtsiao
 * @date 2026-04-21
 */
public interface ILandAttachmentService 
{
    /**
     * 查询地块附件
     * 
     * @param attachmentId 地块附件 ID
     * @return 地块附件
     */
    public LandAttachment selectLandAttachmentById(Long attachmentId);

    /**
     * 查询地块附件列表
     * 
     * @param landAttachment 地块附件
     * @return 地块附件集合
     */
    public List<LandAttachment> selectLandAttachmentList(LandAttachment landAttachment);

    /**
     * 根据地块 ID 查询附件列表
     * 
     * @param landId 地块 ID
     * @return 附件列表
     */
    public List<LandAttachment> selectLandAttachmentsByLandId(Long landId);

    /**
     * 新增地块附件
     * 
     * @param landAttachment 地块附件
     * @return 结果
     */
    public int insertLandAttachment(LandAttachment landAttachment);

    /**
     * 修改地块附件
     * 
     * @param landAttachment 地块附件
     * @return 结果
     */
    public int updateLandAttachment(LandAttachment landAttachment);

    /**
     * 批量删除地块附件
     * 
     * @param attachmentIds 需要删除的地块附件 ID
     * @return 结果
     */
    public int deleteLandAttachmentByIds(Long[] attachmentIds);

    /**
     * 删除地块附件信息
     * 
     * @param attachmentId 地块附件 ID
     * @return 结果
     */
    public int deleteLandAttachmentById(Long attachmentId);
}
