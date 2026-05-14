package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestLandClearing;

public interface ForestLandClearingMapper 
{
    public ForestLandClearing selectForestLandClearingById(Long clearingId);
    public ForestLandClearing selectForestLandClearingByLandId(Long landId);
    public List<ForestLandClearing> selectForestLandClearingList(ForestLandClearing forestLandClearing);
    public int insertForestLandClearing(ForestLandClearing forestLandClearing);
    public int updateForestLandClearing(ForestLandClearing forestLandClearing);
    public int deleteForestLandClearingById(Long clearingId);
    public int deleteForestLandClearingByIds(Long[] clearingIds);
}