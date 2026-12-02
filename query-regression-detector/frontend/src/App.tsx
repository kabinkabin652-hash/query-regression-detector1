import React, { useState, useEffect } from 'react';
import { User, Organisation, RegressionAlert } from './types';
import { api } from './services/api';
import { Header } from './components/Header';
import { Sidebar, NavTab } from './components/Sidebar';
import { DashboardPage } from './pages/DashboardPage';
import { QueryDetailsPage } from './pages/QueryDetailsPage';
import { ReleaseTimelinePage } from './pages/ReleaseTimelinePage';
import { EvaluationPage } from './pages/EvaluationPage';

export const App: React.FC = () => {
  const [currentUser, setCurrentUser] = useState<User>({
    email: 'admin@example.local',
    role: 'Platform Admin',
    organisation_id: null
  });

  const [selectedOrgId, setSelectedOrgId] = useState<string>('');
  const [activeTab, setActiveTab] = useState<NavTab>('dashboard');
  const [activeQueryId, setActiveQueryId] = useState<string>('QRY_042');
  const [orgs, setOrgs] = useState<Organisation[]>([]);
  const [regressions, setRegressions] = useState<RegressionAlert[]>([]);
  const [isAnalyzing, setIsAnalyzing] = useState<boolean>(false);

  // Synchronize organisation filter when user role changes
  const handleUserChange = (newUser: User) => {
    setCurrentUser(newUser);
    if (newUser.role !== 'Platform Admin' && newUser.organisation_id) {
      setSelectedOrgId(newUser.organisation_id);
    } else {
      setSelectedOrgId('');
    }
  };

  useEffect(() => {
    async function loadInitialData() {
      try {
        const [orgList, regList] = await Promise.all([
          api.getOrganisations(currentUser.email),
          api.getRegressions(currentUser.email, selectedOrgId)
        ]);
        setOrgs(orgList);
        setRegressions(regList);
      } catch (err) {
        console.error('Failed to load dashboard data', err);
      }
    }
    loadInitialData();
  }, [currentUser.email, selectedOrgId]);

  const handleSelectQuery = (queryId: string) => {
    setActiveQueryId(queryId);
    setActiveTab('query');
  };

  const handleTriggerDemo = () => {
    // Jump directly to DEMO query QRY_042 regression investigation
    setSelectedOrgId('ORG_001');
    setActiveQueryId('QRY_042');
    setActiveTab('query');
  };

  const handleTriggerAnalysis = async () => {
    setIsAnalyzing(true);
    try {
      await api.runAnalysis(currentUser.email, selectedOrgId);
      const regList = await api.getRegressions(currentUser.email, selectedOrgId);
      setRegressions(regList);
    } catch (err) {
      console.error('Analysis trigger failed', err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100 font-sans selection:bg-cyan-500/30 selection:text-cyan-200">
      <Header
        currentUser={currentUser}
        onUserChange={handleUserChange}
        selectedOrgId={selectedOrgId}
        onOrgChange={setSelectedOrgId}
        orgs={orgs}
        onTriggerDemo={handleTriggerDemo}
        onTriggerAnalysis={handleTriggerAnalysis}
        isAnalyzing={isAnalyzing}
      />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar
          activeTab={activeTab}
          onTabChange={setActiveTab}
          activeQueryId={activeQueryId}
        />

        <main className="flex-1 p-6 overflow-y-auto max-w-7xl mx-auto w-full">
          {activeTab === 'dashboard' && (
            <DashboardPage
              regressions={regressions}
              onSelectQuery={handleSelectQuery}
              selectedOrgId={selectedOrgId}
            />
          )}

          {activeTab === 'query' && (
            <QueryDetailsPage
              queryId={activeQueryId}
              userEmail={currentUser.email}
              onBack={() => setActiveTab('dashboard')}
            />
          )}

          {activeTab === 'releases' && (
            <ReleaseTimelinePage
              userEmail={currentUser.email}
              selectedOrgId={selectedOrgId}
              onSelectQuery={handleSelectQuery}
            />
          )}

          {activeTab === 'evaluation' && (
            <EvaluationPage
              userEmail={currentUser.email}
            />
          )}
        </main>
      </div>
    </div>
  );
};

export default App;
