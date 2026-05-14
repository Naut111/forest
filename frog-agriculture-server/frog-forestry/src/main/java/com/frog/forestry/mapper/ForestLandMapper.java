package com.frog.forestry.mapper;

import java.util.List;
import com.frog.forestry.domain.ForestLand;

/**
 * 林地Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface ForestLandMapper
{
    /**
     * 查询林地
     *
     * @param landId 林地主键
     * @return 林地
     */
    public ForestLand selectForestLandByLandId(Long landId);

    /**
     * 查询林地列表
     *
     * @param forestLand 林地
     * @return 林地集合
     */
    public List<ForestLand> selectForestLandList(ForestLand forestLand);

    /**
     * 新增林地
     *
     * @param forestLand 林地
     * @return 结果
     */
    public int insertForestLand(ForestLand forestLand);

    /**
     * 修改林地
     *
     * @param forestLand 林地
     * @return 结果
     */
    public int updateForestLand(ForestLand forestLand);

    /**
     * 删除林地
     *
     * @param landId 林地主键
     * @return 结果
     */
    public int deleteForestLandByLandId(Long landId);

    /**
     * 批量删除林地
     *
     * @param landIds 需要删除的数据主键集合
     * @return 结果
     */
    public int deleteForestLandByLandIds(Long[] landIds);
}
