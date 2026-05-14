package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestCanopySurvey;

public interface ForestCanopySurveyMapper 
{
    public ForestCanopySurvey selectForestCanopySurveyById(Long surveyId);
    public ForestCanopySurvey selectForestCanopySurveyByLandId(Long landId);
    public List<ForestCanopySurvey> selectForestCanopySurveyList(ForestCanopySurvey forestCanopySurvey);
    public int insertForestCanopySurvey(ForestCanopySurvey forestCanopySurvey);
    public int updateForestCanopySurvey(ForestCanopySurvey forestCanopySurvey);
    public int deleteForestCanopySurveyById(Long surveyId);
    public int deleteForestCanopySurveyByIds(Long[] surveyIds);
}