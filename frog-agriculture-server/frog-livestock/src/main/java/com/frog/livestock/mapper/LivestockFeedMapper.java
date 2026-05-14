package com.frog.livestock.mapper;

import java.util.List;
import com.frog.livestock.domain.LivestockFeed;

/**
 * 饲料Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface LivestockFeedMapper
{
    public LivestockFeed selectLivestockFeedByFeedId(Long feedId);

    public List<LivestockFeed> selectLivestockFeedList(LivestockFeed livestockFeed);

    public int insertLivestockFeed(LivestockFeed livestockFeed);

    public int updateLivestockFeed(LivestockFeed livestockFeed);

    public int deleteLivestockFeedByFeedId(Long feedId);

    public int deleteLivestockFeedByFeedIds(Long[] feedIds);
}
