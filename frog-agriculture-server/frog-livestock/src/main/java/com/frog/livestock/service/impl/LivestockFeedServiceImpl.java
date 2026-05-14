package com.frog.livestock.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.livestock.mapper.LivestockFeedMapper;
import com.frog.livestock.domain.LivestockFeed;
import com.frog.livestock.service.ILivestockFeedService;
import com.frog.common.annotation.TenantScope;

/**
 * 饲料Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class LivestockFeedServiceImpl implements ILivestockFeedService
{
    @Autowired
    private LivestockFeedMapper livestockFeedMapper;

    @Override
    public LivestockFeed selectLivestockFeedByFeedId(Long feedId)
    {
        return livestockFeedMapper.selectLivestockFeedByFeedId(feedId);
    }

    @TenantScope
    @Override
    public List<LivestockFeed> selectLivestockFeedList(LivestockFeed livestockFeed)
    {
        return livestockFeedMapper.selectLivestockFeedList(livestockFeed);
    }

    @Override
    public int insertLivestockFeed(LivestockFeed livestockFeed)
    {
        livestockFeed.setCreateBy(SecurityUtils.getUserId().toString());
        livestockFeed.setCreateTime(DateUtils.getNowDate());
        return livestockFeedMapper.insertLivestockFeed(livestockFeed);
    }

    @Override
    public int updateLivestockFeed(LivestockFeed livestockFeed)
    {
        livestockFeed.setUpdateBy(SecurityUtils.getUserId().toString());
        livestockFeed.setUpdateTime(DateUtils.getNowDate());
        return livestockFeedMapper.updateLivestockFeed(livestockFeed);
    }

    @Override
    public int deleteLivestockFeedByFeedIds(Long[] feedIds)
    {
        return livestockFeedMapper.deleteLivestockFeedByFeedIds(feedIds);
    }

    @Override
    public int deleteLivestockFeedByFeedId(Long feedId)
    {
        return livestockFeedMapper.deleteLivestockFeedByFeedId(feedId);
    }
}
