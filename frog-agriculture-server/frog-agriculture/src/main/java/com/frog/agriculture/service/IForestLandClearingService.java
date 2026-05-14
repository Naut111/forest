package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestLandClearing;

public interface IForestLandClearingService 
{
    public ForestLandClearing selectForestLandClearingById(Long clearingId);
    public ForestLandClearing selectForestLandClearingByLandId(Long landId);
    public List<ForestLandClearing> selectForestLandClearingList(ForestLandClearing forestLandClearing);
    public int insertForestLandClearing(ForestLandClearing forestLandClearing);
    public int updateForestLandClearing(ForestLandClearing forestLandClearing);
    public int deleteForestLandClearingByIds(Long[] clearingIds);
    public int deleteForestLandClearingById(Long clearingId);
}