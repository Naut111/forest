package com.frog.livestock.service;

import java.util.List;
import com.frog.livestock.domain.LivestockFacility;

/**
 * 养殖设施Service接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface ILivestockFacilityService
{
    public LivestockFacility selectLivestockFacilityByFacilityId(Long facilityId);

    public List<LivestockFacility> selectLivestockFacilityList(LivestockFacility livestockFacility);

    public int insertLivestockFacility(LivestockFacility livestockFacility);

    public int updateLivestockFacility(LivestockFacility livestockFacility);

    public int deleteLivestockFacilityByFacilityIds(Long[] facilityIds);

    public int deleteLivestockFacilityByFacilityId(Long facilityId);
}
