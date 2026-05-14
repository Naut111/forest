package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestCanopySurvey;

public interface IForestCanopySurveyService 
{
    public ForestCanopySurvey selectForestCanopySurveyById(Long surveyId);
    public ForestCanopySurvey selectForestCanopySurveyByLandId(Long landId);
    public List<ForestCanopySurvey> selectForestCanopySurveyList(ForestCanopySurvey forestCanopySurvey);
    public int insertForestCanopySurvey(ForestCanopySurvey forestCanopySurvey);
    public int updateForestCanopySurvey(ForestCanopySurvey forestCanopySurvey);
    public int deleteForestCanopySurveyByIds(Long[] surveyIds);
    public int deleteForestCanopySurveyById(Long surveyId);
}