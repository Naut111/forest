package com.frog.livestock.service;

import java.util.List;
import com.frog.livestock.domain.LivestockFeed;

/**
 * 饲料Service接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface ILivestockFeedService
{
    public LivestockFeed selectLivestockFeedByFeedId(Long feedId);

    public List<LivestockFeed> selectLivestockFeedList(LivestockFeed livestockFeed);

    public int insertLivestockFeed(LivestockFeed livestockFeed);

    public int updateLivestockFeed(LivestockFeed livestockFeed);

    public int deleteLivestockFeedByFeedIds(Long[] feedIds);

    public int deleteLivestockFeedByFeedId(Long feedId);
}
