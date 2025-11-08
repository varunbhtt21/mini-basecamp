import { useParams, useNavigate } from "react-router-dom";
import { useProject } from "@/hooks/useProjects";
import { useTodoLists } from "@/hooks/useTodoLists";
import { useAuth } from "@/contexts/AuthContext";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ArrowLeft, Users, ListTodo, LogOut } from "lucide-react";
import { CreateTodoListDialog } from "@/components/todos/CreateTodoListDialog";
import { Link } from "react-router-dom";
import { toast } from "sonner";

export default function ProjectDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const projectId = Number(id);
  const { logout } = useAuth();

  const { data: project, isLoading: projectLoading } = useProject(projectId);
  const { data: todoLists, isLoading: listsLoading } = useTodoLists(projectId);

  const handleLogout = async () => {
    try {
      await logout();
      toast.success("Signed out successfully");
      navigate("/login");
    } catch (error) {
      toast.error("Failed to sign out");
    }
  };

  if (projectLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    );
  }

  if (!project) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold mb-2">Project not found</h2>
          <Button onClick={() => navigate("/")}>Go back to dashboard</Button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      <div className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-6">
          <Button
            variant="ghost"
            onClick={() => navigate("/")}
            className="glass-subtle hover:glass transition-all"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Projects
          </Button>
          <Button
            variant="outline"
            onClick={handleLogout}
            className="glass-subtle hover:glass transition-all duration-300 hover:scale-105 button-press group font-semibold"
          >
            <LogOut className="mr-2 h-4 w-4 group-hover:rotate-12 transition-transform duration-300" />
            <span>Sign Out</span>
          </Button>
        </div>

        {/* Project Header */}
        <div className="glass-strong rounded-2xl p-8 shadow-2xl mb-8">
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-center gap-3">
              <div
                className="h-5 w-5 rounded-full shadow-lg ring-2 ring-white/50"
                style={{ backgroundColor: project.color }}
              />
              <h1 className="text-4xl font-bold tracking-tight">{project.name}</h1>
              {project.status === "ARCHIVED" && (
                <Badge variant="secondary" className="glass-subtle">Archived</Badge>
              )}
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm" className="glass-subtle hover:glass">
                <Users className="mr-2 h-4 w-4" />
                {project.member_count} Members
              </Button>
            </div>
          </div>
          {project.description && (
            <p className="text-lg text-muted-foreground">{project.description}</p>
          )}
        </div>

        {/* Todo Lists Section */}
        <div className="glass rounded-2xl p-6 shadow-xl mb-6">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-bold tracking-tight">Todo Lists</h2>
            <CreateTodoListDialog projectId={projectId} />
          </div>
        </div>

        {listsLoading ? (
          <div className="flex justify-center py-12">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
          </div>
        ) : todoLists && todoLists.length > 0 ? (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {todoLists.map((list) => (
              <Link key={list.id} to={`/projects/${projectId}/lists/${list.id}`}>
                <Card className="group h-full transition-all hover:shadow-lg hover:scale-[1.02] hover:border-primary/50">
                  <CardHeader>
                    <CardTitle className="group-hover:text-primary transition-colors text-xl">
                      {list.name}
                    </CardTitle>
                    {list.description && (
                      <CardDescription className="line-clamp-2">
                        {list.description}
                      </CardDescription>
                    )}
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center gap-2 text-sm text-muted-foreground glass-subtle rounded-lg px-3 py-2">
                      <ListTodo className="h-4 w-4" />
                      <span className="font-medium">{list.todos?.length || 0} todos</span>
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center py-20">
            <div className="glass-strong rounded-2xl p-12 text-center shadow-xl max-w-md">
              <div className="glass rounded-full w-20 h-20 flex items-center justify-center mx-auto mb-6">
                <ListTodo className="h-10 w-10 text-primary" />
              </div>
              <h3 className="text-2xl font-bold mb-3">No todo lists yet</h3>
              <p className="text-muted-foreground mb-8 text-lg">
                Create your first todo list to start organizing tasks
              </p>
              <CreateTodoListDialog projectId={projectId} />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
