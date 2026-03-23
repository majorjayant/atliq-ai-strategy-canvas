import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import * as LucideIcons from 'lucide-react';
import { AppHeader } from '@/components/AppHeader';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
import { Sparkles, ArrowRight, Layers } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const CATEGORY_COLORS = {
  Strategy: 'bg-blue-500/10 text-blue-500 border-blue-500/20',
  Goals: 'bg-green-500/10 text-green-500 border-green-500/20',
  Business: 'bg-purple-500/10 text-purple-500 border-purple-500/20',
  Agile: 'bg-amber-500/10 text-amber-500 border-amber-500/20',
};

export const TemplateLibrary = () => {
  const navigate = useNavigate();
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(null);

  useEffect(() => {
    const loadTemplates = async () => {
      try {
        const response = await axios.get(`${API}/templates`);
        setTemplates(response.data);
      } catch (error) {
        console.error('Failed to load templates:', error);
        toast.error('Failed to load templates');
      } finally {
        setLoading(false);
      }
    };
    loadTemplates();
  }, []);

  const handleUseTemplate = async (templateId) => {
    setCreating(templateId);
    try {
      const response = await axios.post(`${API}/templates/${templateId}/create`);
      if (response.data.success) {
        toast.success('Canvas created from template!');
        navigate(`/canvas/${response.data.canvas_id}`);
      }
    } catch (error) {
      console.error('Template create error:', error);
      toast.error('Failed to create canvas from template');
    } finally {
      setCreating(null);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background">
        <AppHeader showBackToDashboard />
        <div className="flex items-center justify-center py-24">
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
            <p className="mt-4 text-muted-foreground">Loading templates...</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background" data-testid="template-library">
      <AppHeader showBackToDashboard />

      {/* Header */}
      <div className="border-b border-border bg-gradient-to-r from-primary/10 via-background to-background">
        <div className="max-w-7xl mx-auto px-4 md:px-8 py-12">
          <div className="flex items-center gap-3 mb-4">
            <Layers className="w-8 h-8 text-primary" />
            <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight" data-testid="templates-title">
              Canvas Templates
            </h1>
          </div>
          <p className="text-lg text-muted-foreground max-w-2xl">
            Start with a proven framework. Choose a template and customize it for your needs.
          </p>
        </div>
      </div>

      {/* Template Grid */}
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-12">
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {templates.map((template) => {
            const IconComponent = LucideIcons[template.icon] || LucideIcons.FileText;
            const categoryColor = CATEGORY_COLORS[template.category] || 'bg-muted text-muted-foreground';

            return (
              <div
                key={template.id}
                className="canvas-card hover:border-primary/50 transition-all group"
                data-testid={`template-card-${template.id}`}
              >
                <div className="flex items-start gap-4 mb-4">
                  <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0">
                    <IconComponent className="w-6 h-6 text-primary" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-lg font-bold mb-1">{template.name}</h3>
                    <span className={`inline-flex px-2 py-0.5 rounded-full text-xs font-medium border ${categoryColor}`}>
                      {template.category}
                    </span>
                  </div>
                </div>

                <p className="text-sm text-muted-foreground mb-4 line-clamp-2">
                  {template.description}
                </p>

                <div className="flex items-center gap-4 text-xs text-muted-foreground mb-4">
                  <span>{template.section_count} phases</span>
                  <span>{template.question_count} questions</span>
                </div>

                <Button
                  onClick={() => handleUseTemplate(template.id)}
                  disabled={creating === template.id}
                  className="w-full"
                  variant="outline"
                  data-testid={`use-template-btn-${template.id}`}
                >
                  {creating === template.id ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary mr-2" />
                      Creating...
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-4 h-4 mr-2" />
                      Use This Template
                      <ArrowRight className="w-4 h-4 ml-2" />
                    </>
                  )}
                </Button>
              </div>
            );
          })}
        </div>

        {/* Custom Canvas CTA */}
        <div className="mt-12 text-center">
          <p className="text-muted-foreground mb-4">
            Don't see what you need? Build your own from scratch.
          </p>
          <Button onClick={() => navigate('/builder')} variant="outline" size="lg">
            <Sparkles className="w-4 h-4 mr-2" />
            Create Custom Canvas
          </Button>
        </div>
      </div>
    </div>
  );
};
