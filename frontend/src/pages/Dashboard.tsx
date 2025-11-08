import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useProjects } from "@/hooks/useProjects";
import { useAuth } from "@/contexts/AuthContext";
import { ProjectCard } from "@/components/projects/ProjectCard";
import { CreateProjectDialog } from "@/components/projects/CreateProjectDialog";
import { Button } from "@/components/ui/button";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { LogOut, User } from "lucide-react";
import { toast } from "sonner";

export default function Dashboard() {
  const [status, setStatus] = useState<"ACTIVE" | "ARCHIVED">("ACTIVE");
  const { data: projects, isLoading } = useProjects(status);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await logout();
      toast.success("Signed out successfully");
      navigate("/login");
    } catch (error) {
      toast.error("Failed to sign out");
    }
  };

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      <div className="container mx-auto px-4 py-8">
        {/* User Info Bar */}
        <div className="glass rounded-xl p-4 shadow-lg mb-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="glass-strong rounded-full p-2.5">
                <User className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-sm font-medium">Welcome back,</p>
                <p className="font-semibold text-lg">{user?.full_name || user?.email}</p>
              </div>
            </div>
            <Button
              variant="outline"
              onClick={handleLogout}
              className="glass-subtle hover:glass transition-all duration-300 hover:scale-105 button-press group font-semibold"
            >
              <LogOut className="mr-2 h-4 w-4 group-hover:rotate-12 transition-transform duration-300" />
              <span>Sign Out</span>
            </Button>
          </div>
        </div>

        {/* Header Section */}
        <div className="mb-8">
          <div className="glass-strong rounded-2xl p-8 shadow-2xl mb-6">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-4xl font-bold tracking-tight mb-2">Projects</h1>
                <p className="text-lg text-muted-foreground">Manage your projects and collaborate with your team</p>
              </div>
              <CreateProjectDialog />
            </div>
          </div>

          {/* Tabs */}
          <Tabs value={status} onValueChange={(v) => setStatus(v as "ACTIVE" | "ARCHIVED")}>
            <TabsList className="glass h-12 p-1">
              <TabsTrigger value="ACTIVE" className="px-6 data-[state=active]:glass-strong">
                Active
              </TabsTrigger>
              <TabsTrigger value="ARCHIVED" className="px-6 data-[state=active]:glass-strong">
                Archived
              </TabsTrigger>
            </TabsList>
          </Tabs>
        </div>

        {/* Projects Grid */}
        {projects && projects.length > 0 ? (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {projects.map((project) => (
              <ProjectCard key={project.id} project={project} />
            ))}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center py-20">
            <div className="glass-strong rounded-2xl p-12 text-center shadow-xl max-w-md">
              <div className="glass rounded-full w-20 h-20 flex items-center justify-center mx-auto mb-6">
                <svg
                  className="w-10 h-10 text-primary"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                  />
                </svg>
              </div>
              <h3 className="text-2xl font-bold mb-3">No projects yet</h3>
              <p className="text-muted-foreground mb-8 text-lg">
                {status === "ACTIVE"
                  ? "Create your first project to get started"
                  : "No archived projects"}
              </p>
              {status === "ACTIVE" && <CreateProjectDialog />}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
