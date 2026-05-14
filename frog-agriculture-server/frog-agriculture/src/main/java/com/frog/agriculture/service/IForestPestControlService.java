package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestPestControl;

public interface IForestPestControlService 
{
    public ForestPestControl selectForestPestControlById(Long controlId);
    public ForestPestControl selectForestPestControlByLandId(Long landId);
    public List<ForestPestControl> selectForestPestControlList(ForestPestControl forestPestControl);
    public int insertForestPestControl(ForestPestControl forestPestControl);
    public int updateForestPestControl(ForestPestControl forestPestControl);
    public int deleteForestPestControlByIds(Long[] controlIds);
    public int deleteForestPestControlById(Long controlId);
}