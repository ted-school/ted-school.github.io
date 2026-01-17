/*
 * SchoolFlow OS v5.0 - C# ASP.NET Core Backend
 * Основной сервер для хранения всех данных
 * 
 * Установка:
 * dotnet new webapi -n SchoolFlowAPI
 * dotnet add package EntityFramework.Core
 * dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL
 * dotnet add package System.IdentityModel.Tokens.Jwt
 */

using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;
using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Text;
using BCrypt.Net;
using System.Text.Json.Serialization;

namespace SchoolFlowAPI;

// ==========================================
// 1. MODELS
// ==========================================

public enum UserRole { Student, Teacher, Admin }

public class User
{
    public Guid Id { get; set; }
    public string Email { get; set; }
    public string PasswordHash { get; set; }
    public string Name { get; set; }
    public UserRole Role { get; set; }
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public DateTime UpdatedAt { get; set; } = DateTime.UtcNow;
    public bool IsActive { get; set; } = true;
}

public class Student : User
{
    public string Class { get; set; }
    public DateTime? BirthDate { get; set; }
    public Guid? SchoolId { get; set; }
}

public class Teacher : User
{
    public string VerifiedMethod { get; set; } // "code" или "age_verified"
    public DateTime? VerifiedAt { get; set; }
    public Guid? SchoolId { get; set; }
}

public class Book
{
    public Guid Id { get; set; }
    public string Title { get; set; }
    public string Author { get; set; }
    public string Description { get; set; }
    public string PdfUrl { get; set; }
    public string CoverImageUrl { get; set; }
    public string ClassLevels { get; set; }
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}

public class Game
{
    public Guid Id { get; set; }
    public string Title { get; set; }
    public string Url { get; set; }
    public string Description { get; set; }
    public string PreviewImageUrl { get; set; }
    public string IframeSandboxAttrs { get; set; }
    public int MinPlayTimeSeconds { get; set; } = 900; // 15 минут
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}

public class Test
{
    public Guid Id { get; set; }
    public string Title { get; set; }
    public Guid CreatorId { get; set; }
    public string Subject { get; set; }
    public string ClassLevel { get; set; }
    public int DurationMinutes { get; set; }
    public string Questions { get; set; } // JSON
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public DateTime UpdatedAt { get; set; } = DateTime.UtcNow;
}

public class StudentProgress
{
    public Guid Id { get; set; }
    public Guid StudentId { get; set; }
    public string ResourceType { get; set; } // "book" или "game"
    public Guid ResourceId { get; set; }
    public int TotalTimeMinutes { get; set; }
    public int SessionCount { get; set; }
    public int Score { get; set; }
    public bool Completed { get; set; }
    public DateTime LastActiveAt { get; set; }
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}

public class SessionLog
{
    public Guid Id { get; set; }
    public Guid StudentId { get; set; }
    public Guid ResourceId { get; set; }
    public string ResourceType { get; set; }
    public DateTime StartTime { get; set; }
    public DateTime? EndTime { get; set; }
    public int DurationSeconds { get; set; }
    public bool Qualified { get; set; } // >= 900 сек?
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}

public class TestResult
{
    public Guid Id { get; set; }
    public Guid StudentId { get; set; }
    public Guid TestId { get; set; }
    public string Answers { get; set; } // JSON
    public int Score { get; set; }
    public int MaxScore { get; set; }
    public decimal Percentage { get; set; }
    public DateTime SubmittedAt { get; set; } = DateTime.UtcNow;
    public DateTime? GradedAt { get; set; }
}

public class ActivityLog
{
    public Guid Id { get; set; }
    public Guid UserId { get; set; }
    public string Action { get; set; } // "login", "read_book", "play_game", "submit_test"
    public string ResourceType { get; set; }
    public Guid? ResourceId { get; set; }
    public string IpAddress { get; set; }
    public string UserAgent { get; set; }
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}

// ==========================================
// 2. DATABASE CONTEXT
// ==========================================

public class SchoolFlowDbContext : DbContext
{
    public SchoolFlowDbContext(DbContextOptions<SchoolFlowDbContext> options) 
        : base(options) { }

    public DbSet<User> Users { get; set; }
    public DbSet<Student> Students { get; set; }
    public DbSet<Teacher> Teachers { get; set; }
    public DbSet<Book> Books { get; set; }
    public DbSet<Game> Games { get; set; }
    public DbSet<Test> Tests { get; set; }
    public DbSet<StudentProgress> StudentProgress { get; set; }
    public DbSet<SessionLog> SessionLogs { get; set; }
    public DbSet<TestResult> TestResults { get; set; }
    public DbSet<ActivityLog> ActivityLogs { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        // Индексы
        modelBuilder.Entity<Student>()
            .HasIndex(s => s.Class);

        modelBuilder.Entity<StudentProgress>()
            .HasIndex(sp => new { sp.StudentId, sp.ResourceId });

        modelBuilder.Entity<ActivityLog>()
            .HasIndex(al => new { al.UserId, al.CreatedAt })
            .IsDescending(false, true);

        modelBuilder.Entity<TestResult>()
            .HasIndex(tr => tr.StudentId);
    }
}

// ==========================================
// 3. AUTH DTO
// ==========================================

public class RegisterRequest
{
    public string Email { get; set; }
    public string Password { get; set; }
    public string Name { get; set; }
    public string Role { get; set; } // "student" или "teacher"
    public string Class { get; set; } // для студента
    public DateTime? BirthDate { get; set; }
    public string TeacherCode { get; set; } // для учителя (вариант 1)
}

public class LoginRequest
{
    public string Email { get; set; }
    public string Password { get; set; }
}

public class AuthResponse
{
    public bool Success { get; set; }
    public string Token { get; set; }
    public string UserId { get; set; }
    public string Name { get; set; }
    public string Role { get; set; }
    public string Message { get; set; }
}

// ==========================================
// 4. AUTH CONTROLLER
// ==========================================

[ApiController]
[Route("api/[controller]")]
public class AuthController : ControllerBase
{
    private readonly SchoolFlowDbContext _context;
    private readonly IConfiguration _config;
    private const string SECRET_TEACHER_CODE = "TEACHER2024SECRET";
    private const int MIN_TEACHER_AGE = 18;

    public AuthController(SchoolFlowDbContext context, IConfiguration config)
    {
        _context = context;
        _config = config;
    }

    // POST /api/auth/register
    [HttpPost("register")]
    public async Task<ActionResult<AuthResponse>> Register(RegisterRequest request)
    {
        // Валидация
        if (string.IsNullOrEmpty(request.Email) || string.IsNullOrEmpty(request.Password))
            return BadRequest(new AuthResponse { Success = false, Message = "Email and password required" });

        if (request.Password.Length < 8 || !System.Text.RegularExpressions.Regex.IsMatch(request.Password, @"[a-zA-Z]") 
            || !System.Text.RegularExpressions.Regex.IsMatch(request.Password, @"\d"))
            return BadRequest(new AuthResponse { Success = false, Message = "Password must contain letters and numbers (min 8 chars)" });

        // Проверить, что email не существует
        if (await _context.Users.AnyAsync(u => u.Email == request.Email))
            return BadRequest(new AuthResponse { Success = false, Message = "Email already registered" });

        var role = request.Role == "teacher" ? UserRole.Teacher : UserRole.Student;

        // Проверка учителя
        if (role == UserRole.Teacher)
        {
            // Вариант 1: Код
            if (!string.IsNullOrEmpty(request.TeacherCode))
            {
                if (request.TeacherCode != SECRET_TEACHER_CODE)
                    return BadRequest(new AuthResponse { Success = false, Message = "Invalid teacher code" });
            }
            // Вариант 2: Возраст
            else if (request.BirthDate.HasValue)
            {
                var age = DateTime.UtcNow.Year - request.BirthDate.Value.Year;
                if (age < MIN_TEACHER_AGE)
                    return BadRequest(new AuthResponse { Success = false, Message = "Teachers must be 18+ years old" });
            }
            else
            {
                return BadRequest(new AuthResponse { Success = false, Message = "Teacher code or birth date required" });
            }
        }

        // Создать пользователя
        var user = new User
        {
            Id = Guid.NewGuid(),
            Email = request.Email,
            PasswordHash = BCrypt.Net.BCrypt.HashPassword(request.Password, 12),
            Name = request.Name,
            Role = role,
            CreatedAt = DateTime.UtcNow
        };

        _context.Users.Add(user);

        // Если студент
        if (role == UserRole.Student && !string.IsNullOrEmpty(request.Class))
        {
            var student = new Student
            {
                Id = user.Id,
                Email = user.Email,
                PasswordHash = user.PasswordHash,
                Name = user.Name,
                Role = user.Role,
                Class = request.Class,
                BirthDate = request.BirthDate
            };
            _context.Students.Add(student);
        }

        await _context.SaveChangesAsync();

        // Логирование
        var log = new ActivityLog
        {
            Id = Guid.NewGuid(),
            UserId = user.Id,
            Action = "register",
            IpAddress = HttpContext.Connection.RemoteIpAddress?.ToString()
        };
        _context.ActivityLogs.Add(log);
        await _context.SaveChangesAsync();

        var token = GenerateJwtToken(user);

        return Ok(new AuthResponse
        {
            Success = true,
            Token = token,
            UserId = user.Id.ToString(),
            Name = user.Name,
            Role = user.Role.ToString()
        });
    }

    // POST /api/auth/login
    [HttpPost("login")]
    public async Task<ActionResult<AuthResponse>> Login(LoginRequest request)
    {
        var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == request.Email);

        if (user == null || !BCrypt.Net.BCrypt.Verify(request.Password, user.PasswordHash))
            return Unauthorized(new AuthResponse { Success = false, Message = "Invalid email or password" });

        if (!user.IsActive)
            return Unauthorized(new AuthResponse { Success = false, Message = "Account is disabled" });

        var token = GenerateJwtToken(user);

        // Логирование
        var log = new ActivityLog
        {
            Id = Guid.NewGuid(),
            UserId = user.Id,
            Action = "login",
            IpAddress = HttpContext.Connection.RemoteIpAddress?.ToString(),
            UserAgent = HttpContext.Request.Headers["User-Agent"].ToString()
        };
        _context.ActivityLogs.Add(log);
        await _context.SaveChangesAsync();

        return Ok(new AuthResponse
        {
            Success = true,
            Token = token,
            UserId = user.Id.ToString(),
            Name = user.Name,
            Role = user.Role.ToString()
        });
    }

    private string GenerateJwtToken(User user)
    {
        var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(_config["Jwt:Secret"]));
        var credentials = new SigningCredentials(key, SecurityAlgorithms.HmacSha256);

        var claims = new[]
        {
            new Claim("sub", user.Id.ToString()),
            new Claim("name", user.Name),
            new Claim("email", user.Email),
            new Claim(ClaimTypes.Role, user.Role.ToString())
        };

        var token = new JwtSecurityToken(
            issuer: _config["Jwt:Issuer"],
            audience: _config["Jwt:Audience"],
            claims: claims,
            expires: DateTime.UtcNow.AddHours(24),
            signingCredentials: credentials
        );

        return new JwtSecurityTokenHandler().WriteToken(token);
    }
}

// ==========================================
// 5. PROGRESS CONTROLLER
// ==========================================

[ApiController]
[Route("api/[controller]")]
[Authorize]
public class ProgressController : ControllerBase
{
    private readonly SchoolFlowDbContext _context;

    public ProgressController(SchoolFlowDbContext context)
    {
        _context = context;
    }

    [HttpPost("heartbeat")]
    public async Task<IActionResult> Heartbeat([FromBody] HeartbeatRequest request)
    {
        var userId = User.FindFirst("sub")?.Value;
        if (string.IsNullOrEmpty(userId))
            return Unauthorized();

        // Найти или создать сессию
        var session = await _context.SessionLogs
            .FirstOrDefaultAsync(s => s.Id.ToString() == request.SessionId);

        if (session == null)
        {
            session = new SessionLog
            {
                Id = Guid.Parse(request.SessionId),
                StudentId = Guid.Parse(userId),
                ResourceId = Guid.Parse(request.ResourceId),
                ResourceType = request.Type,
                StartTime = DateTime.UtcNow,
                DurationSeconds = request.DurationSeconds,
                Qualified = request.DurationSeconds >= 900
            };
            _context.SessionLogs.Add(session);
        }
        else
        {
            session.DurationSeconds = request.DurationSeconds;
            session.Qualified = request.DurationSeconds >= 900;
            _context.SessionLogs.Update(session);
        }

        await _context.SaveChangesAsync();

        return Ok(new { success = true, qualified = session.Qualified });
    }

    [HttpPost("end-session")]
    public async Task<IActionResult> EndSession([FromBody] EndSessionRequest request)
    {
        var userId = User.FindFirst("sub")?.Value;
        if (string.IsNullOrEmpty(userId))
            return Unauthorized();

        var session = await _context.SessionLogs
            .FirstOrDefaultAsync(s => s.Id.ToString() == request.SessionId);

        if (session == null)
            return NotFound();

        session.EndTime = DateTime.UtcNow;
        _context.SessionLogs.Update(session);

        // Обновить прогресс студента
        var progress = await _context.StudentProgress
            .FirstOrDefaultAsync(p => p.StudentId == Guid.Parse(userId) 
                && p.ResourceId == session.ResourceId
                && p.ResourceType == session.ResourceType);

        if (progress == null)
        {
            progress = new StudentProgress
            {
                Id = Guid.NewGuid(),
                StudentId = Guid.Parse(userId),
                ResourceId = session.ResourceId,
                ResourceType = session.ResourceType,
                TotalTimeMinutes = session.DurationSeconds / 60,
                SessionCount = 1,
                LastActiveAt = DateTime.UtcNow
            };
            _context.StudentProgress.Add(progress);
        }
        else
        {
            progress.TotalTimeMinutes += session.DurationSeconds / 60;
            progress.SessionCount++;
            progress.LastActiveAt = DateTime.UtcNow;
            _context.StudentProgress.Update(progress);
        }

        await _context.SaveChangesAsync();

        return Ok(new { success = true, qualified = session.Qualified });
    }
}

public class HeartbeatRequest
{
    public string SessionId { get; set; }
    public string Type { get; set; }
    public string ResourceId { get; set; }
    public int DurationSeconds { get; set; }
}

public class EndSessionRequest
{
    public string SessionId { get; set; }
}

// ==========================================
// 6. PROGRAM.CS
// ==========================================

/*
var builder = WebApplication.CreateBuilder(args);

// Database
builder.Services.AddDbContext<SchoolFlowDbContext>(options =>
    options.UseNpgsql(builder.Configuration.GetConnectionString("DefaultConnection")));

// JWT
var jwtSecret = builder.Configuration["Jwt:Secret"];
var key = Encoding.ASCII.GetBytes(jwtSecret);

builder.Services
    .AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuerSigningKey = true,
            IssuerSigningKey = new SymmetricSecurityKey(key),
            ValidateIssuer = true,
            ValidIssuer = builder.Configuration["Jwt:Issuer"],
            ValidateAudience = true,
            ValidAudience = builder.Configuration["Jwt:Audience"],
            ValidateLifetime = true
        };
    });

builder.Services.AddAuthorization();
builder.Services.AddControllers();
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowFrontend", policy =>
    {
        policy.AllowAnyOrigin()
              .AllowAnyMethod()
              .AllowAnyHeader();
    });
});

var app = builder.Build();

app.UseRouting();
app.UseCors("AllowFrontend");
app.UseAuthentication();
app.UseAuthorization();

app.MapControllers();

app.Run("http://0.0.0.0:3000");
*/
