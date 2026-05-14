package com.frog.forestry.service;

import java.util.List;
import com.frog.forestry.domain.ForestLand;

/**
 * 林地Service接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface IForestLandService
{
    public ForestLand selectForestLandByLandId(Long landId);

    public List<ForestLand> selectForestLandList(ForestLand forestLand);

    public int insertForestLand(ForestLand forestLand);

    public int updateForestLand(ForestLand forestLand);

    public int deleteForestLandByLandIds(Long[] landIds);

    public int deleteForestLandByLandId(Long landId);
}
