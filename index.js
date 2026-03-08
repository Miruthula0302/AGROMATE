var __defProp = Object.defineProperty;
var __export = (target, all) => {
  for (var name in all)
    __defProp(target, name, { get: all[name], enumerable: true });
};

// server/index.ts
import express2 from "express";

// server/routes.ts
import { createServer } from "http";

// server/auth.ts
import passport from "passport";
import { Strategy as LocalStrategy } from "passport-local";
import session2 from "express-session";
import { scrypt, randomBytes, timingSafeEqual } from "crypto";
import { promisify } from "util";

// shared/schema.ts
var schema_exports = {};
__export(schema_exports, {
  agriPlannerSessions: () => agriPlannerSessions,
  aiInsights: () => aiInsights,
  cropHistory: () => cropHistory,
  insertAgriPlannerSessionSchema: () => insertAgriPlannerSessionSchema,
  insertAiInsightsSchema: () => insertAiInsightsSchema,
  insertCropHistorySchema: () => insertCropHistorySchema,
  insertIrrigationDetailsSchema: () => insertIrrigationDetailsSchema,
  insertLandDetailsSchema: () => insertLandDetailsSchema,
  insertSoilReportsSchema: () => insertSoilReportsSchema,
  insertUserSchema: () => insertUserSchema,
  irrigationDetails: () => irrigationDetails,
  landDetails: () => landDetails,
  soilReports: () => soilReports,
  users: () => users
});
import { pgTable, text, serial, integer, boolean, timestamp, decimal, date, json } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod";
var users = pgTable("users", {
  id: serial("id").primaryKey(),
  username: text("username").notNull().unique(),
  email: text("email").notNull().unique(),
  password: text("password").notNull(),
  firstName: text("first_name").notNull(),
  lastName: text("last_name").notNull(),
  phoneNumber: text("phone_number"),
  role: text("role").notNull(),
  // 'farmer', 'admin', 'agency'
  preferredLanguage: text("preferred_language").notNull().default("en"),
  // 'en', 'ta'
  isActive: boolean("is_active").notNull().default(true),
  createdAt: timestamp("created_at").notNull().defaultNow(),
  updatedAt: timestamp("updated_at").notNull().defaultNow()
});
var insertUserSchema = createInsertSchema(users).omit({
  id: true,
  createdAt: true,
  updatedAt: true
}).extend({
  password: z.string().min(8, "Password must be at least 8 characters"),
  email: z.string().email("Invalid email address"),
  role: z.enum(["farmer", "admin", "agency"], {
    errorMap: () => ({ message: "Role must be farmer, admin, or agency" })
  }),
  preferredLanguage: z.enum(["en", "ta"]).default("en")
});
var agriPlannerSessions = pgTable("agri_planner_sessions", {
  id: serial("id").primaryKey(),
  userId: integer("user_id").references(() => users.id).notNull(),
  sessionName: text("session_name").notNull(),
  currentStep: integer("current_step").default(1),
  completedSteps: text("completed_steps").array().default([]),
  isCompleted: boolean("is_completed").default(false),
  createdAt: timestamp("created_at").defaultNow(),
  updatedAt: timestamp("updated_at").defaultNow()
});
var landDetails = pgTable("land_details", {
  id: serial("id").primaryKey(),
  sessionId: integer("session_id").references(() => agriPlannerSessions.id).notNull(),
  landArea: decimal("land_area", { precision: 10, scale: 2 }).notNull(),
  landAreaUnit: text("land_area_unit").notNull().default("acres"),
  latitude: decimal("latitude", { precision: 10, scale: 8 }),
  longitude: decimal("longitude", { precision: 11, scale: 8 }),
  address: text("address"),
  soilType: text("soil_type"),
  elevation: decimal("elevation", { precision: 8, scale: 2 }),
  createdAt: timestamp("created_at").defaultNow()
});
var cropHistory = pgTable("crop_history", {
  id: serial("id").primaryKey(),
  sessionId: integer("session_id").references(() => agriPlannerSessions.id).notNull(),
  cropName: text("crop_name").notNull(),
  investmentAmount: decimal("investment_amount", { precision: 12, scale: 2 }),
  actualYield: decimal("actual_yield", { precision: 10, scale: 2 }),
  yieldUnit: text("yield_unit").default("kg"),
  specificYield: decimal("specific_yield", { precision: 10, scale: 4 }),
  loanAvailed: boolean("loan_availed").default(false),
  govtSchemesAvailed: text("govt_schemes_availed").array().default([]),
  adversityFaced: text("adversity_faced"),
  cultivationDuration: integer("cultivation_duration"),
  // in months
  startDate: date("start_date"),
  endDate: date("end_date"),
  profitLoss: decimal("profit_loss", { precision: 12, scale: 2 }),
  createdAt: timestamp("created_at").defaultNow()
});
var irrigationDetails = pgTable("irrigation_details", {
  id: serial("id").primaryKey(),
  sessionId: integer("session_id").references(() => agriPlannerSessions.id).notNull(),
  irrigationMode: text("irrigation_mode").notNull(),
  // drip, sprinkler, flood, rainfed
  irrigationRating: integer("irrigation_rating"),
  // 1-5 scale
  waterSource: text("water_source").array().default([]),
  // borewell, canal, river, tank
  waterAvailability: text("water_availability"),
  // abundant, adequate, scarce
  floodHistory: boolean("flood_history").default(false),
  droughtHistory: boolean("drought_history").default(false),
  floodFrequency: text("flood_frequency"),
  // rare, occasional, frequent
  droughtFrequency: text("drought_frequency"),
  // rare, occasional, frequent
  seasonalWaterTable: text("seasonal_water_table"),
  additionalNotes: text("additional_notes"),
  createdAt: timestamp("created_at").defaultNow()
});
var soilReports = pgTable("soil_reports", {
  id: serial("id").primaryKey(),
  sessionId: integer("session_id").references(() => agriPlannerSessions.id).notNull(),
  hasReport: boolean("has_report").default(false),
  reportFileUrl: text("report_file_url"),
  phLevel: decimal("ph_level", { precision: 3, scale: 1 }),
  organicCarbon: decimal("organic_carbon", { precision: 5, scale: 2 }),
  nitrogen: decimal("nitrogen", { precision: 8, scale: 2 }),
  phosphorus: decimal("phosphorus", { precision: 8, scale: 2 }),
  potassium: decimal("potassium", { precision: 8, scale: 2 }),
  electricConductivity: decimal("electric_conductivity", { precision: 6, scale: 2 }),
  soilTexture: text("soil_texture"),
  fieldCapacity: decimal("field_capacity", { precision: 5, scale: 2 }),
  qualitativeAssessment: json("qualitative_assessment"),
  createdAt: timestamp("created_at").defaultNow()
});
var aiInsights = pgTable("ai_insights", {
  id: serial("id").primaryKey(),
  sessionId: integer("session_id").references(() => agriPlannerSessions.id).notNull(),
  stepNumber: integer("step_number").notNull(),
  stepName: text("step_name").notNull(),
  userParameters: json("user_parameters").notNull(),
  aiResponse: text("ai_response").notNull(),
  insightType: text("insight_type").notNull(),
  // weather, swot, performance, irrigation, soil
  confidence: decimal("confidence", { precision: 3, scale: 2 }),
  createdAt: timestamp("created_at").defaultNow()
});
var insertAgriPlannerSessionSchema = createInsertSchema(agriPlannerSessions).omit({
  id: true,
  createdAt: true,
  updatedAt: true
});
var insertLandDetailsSchema = createInsertSchema(landDetails).omit({
  id: true,
  createdAt: true
});
var insertCropHistorySchema = createInsertSchema(cropHistory).omit({
  id: true,
  createdAt: true
});
var insertIrrigationDetailsSchema = createInsertSchema(irrigationDetails).omit({
  id: true,
  createdAt: true
});
var insertSoilReportsSchema = createInsertSchema(soilReports).omit({
  id: true,
  createdAt: true
});
var insertAiInsightsSchema = createInsertSchema(aiInsights).omit({
  id: true,
  createdAt: true
});

// server/db.ts
import { Pool, neonConfig } from "@neondatabase/serverless";
import { drizzle } from "drizzle-orm/neon-serverless";
import ws from "ws";
neonConfig.webSocketConstructor = ws;
if (!process.env.DATABASE_URL) {
  throw new Error(
    "DATABASE_URL must be set. Did you forget to provision a database?"
  );
}
var pool = new Pool({ connectionString: process.env.DATABASE_URL });
var db = drizzle({ client: pool, schema: schema_exports });

// server/storage.ts
import { eq, and } from "drizzle-orm";
import session from "express-session";
import connectPg from "connect-pg-simple";
var PostgresSessionStore = connectPg(session);
var DatabaseStorage = class {
  sessionStore;
  constructor() {
    this.sessionStore = new PostgresSessionStore({
      pool,
      createTableIfMissing: true
    });
  }
  async getUser(id) {
    const [user] = await db.select().from(users).where(eq(users.id, id));
    return user || void 0;
  }
  async getUserByUsername(username) {
    const [user] = await db.select().from(users).where(eq(users.username, username));
    return user || void 0;
  }
  async getUserByEmail(email) {
    const [user] = await db.select().from(users).where(eq(users.email, email));
    return user || void 0;
  }
  async createUser(insertUser) {
    const [user] = await db.insert(users).values({
      ...insertUser,
      updatedAt: /* @__PURE__ */ new Date()
    }).returning();
    return user;
  }
  // Agri-Planner Session methods
  async createAgriPlannerSession(sessionData) {
    const [session3] = await db.insert(agriPlannerSessions).values({
      ...sessionData,
      updatedAt: /* @__PURE__ */ new Date()
    }).returning();
    return session3;
  }
  async getAgriPlannerSession(id) {
    const [session3] = await db.select().from(agriPlannerSessions).where(eq(agriPlannerSessions.id, id));
    return session3 || void 0;
  }
  async getUserAgriPlannerSessions(userId) {
    return await db.select().from(agriPlannerSessions).where(eq(agriPlannerSessions.userId, userId));
  }
  async updateAgriPlannerSession(id, updates) {
    const [session3] = await db.update(agriPlannerSessions).set({
      ...updates,
      updatedAt: /* @__PURE__ */ new Date()
    }).where(eq(agriPlannerSessions.id, id)).returning();
    return session3;
  }
  // Land Details methods
  async createLandDetails(details) {
    const [landDetail] = await db.insert(landDetails).values(details).returning();
    return landDetail;
  }
  async getLandDetailsBySession(sessionId) {
    const [landDetail] = await db.select().from(landDetails).where(eq(landDetails.sessionId, sessionId));
    return landDetail || void 0;
  }
  async updateLandDetails(sessionId, updates) {
    const [landDetail] = await db.update(landDetails).set(updates).where(eq(landDetails.sessionId, sessionId)).returning();
    return landDetail;
  }
  // Crop History methods
  async createCropHistory(history) {
    const [cropHistoryRecord] = await db.insert(cropHistory).values(history).returning();
    return cropHistoryRecord;
  }
  async getCropHistoryBySession(sessionId) {
    return await db.select().from(cropHistory).where(eq(cropHistory.sessionId, sessionId));
  }
  async deleteCropHistory(id) {
    await db.delete(cropHistory).where(eq(cropHistory.id, id));
  }
  // Irrigation Details methods
  async createIrrigationDetails(details) {
    const [irrigationDetail] = await db.insert(irrigationDetails).values(details).returning();
    return irrigationDetail;
  }
  async getIrrigationDetailsBySession(sessionId) {
    const [irrigationDetail] = await db.select().from(irrigationDetails).where(eq(irrigationDetails.sessionId, sessionId));
    return irrigationDetail || void 0;
  }
  async updateIrrigationDetails(sessionId, updates) {
    const [irrigationDetail] = await db.update(irrigationDetails).set(updates).where(eq(irrigationDetails.sessionId, sessionId)).returning();
    return irrigationDetail;
  }
  // Soil Reports methods
  async createSoilReport(report) {
    const [soilReport] = await db.insert(soilReports).values(report).returning();
    return soilReport;
  }
  async getSoilReportBySession(sessionId) {
    const [soilReport] = await db.select().from(soilReports).where(eq(soilReports.sessionId, sessionId));
    return soilReport || void 0;
  }
  async updateSoilReport(sessionId, updates) {
    const [soilReport] = await db.update(soilReports).set(updates).where(eq(soilReports.sessionId, sessionId)).returning();
    return soilReport;
  }
  // AI Insights methods
  async createAiInsight(insight) {
    const [aiInsight] = await db.insert(aiInsights).values(insight).returning();
    return aiInsight;
  }
  async getAiInsightsBySession(sessionId) {
    return await db.select().from(aiInsights).where(eq(aiInsights.sessionId, sessionId));
  }
  async getAiInsightsByStep(sessionId, stepNumber) {
    return await db.select().from(aiInsights).where(
      and(eq(aiInsights.sessionId, sessionId), eq(aiInsights.stepNumber, stepNumber))
    );
  }
};
var storage = new DatabaseStorage();

// server/auth.ts
import connectPg2 from "connect-pg-simple";
var scryptAsync = promisify(scrypt);
async function hashPassword(password) {
  const salt = randomBytes(16).toString("hex");
  const buf = await scryptAsync(password, salt, 64);
  return `${buf.toString("hex")}.${salt}`;
}
async function comparePasswords(supplied, stored) {
  const [hashed, salt] = stored.split(".");
  const hashedBuf = Buffer.from(hashed, "hex");
  const suppliedBuf = await scryptAsync(supplied, salt, 64);
  return timingSafeEqual(hashedBuf, suppliedBuf);
}
function setupAuth(app2) {
  const PostgresSessionStore2 = connectPg2(session2);
  const sessionSettings = {
    secret: process.env.SESSION_SECRET || "agromate-session-secret-key",
    resave: false,
    saveUninitialized: false,
    store: new PostgresSessionStore2({
      pool,
      createTableIfMissing: true
    }),
    cookie: {
      secure: process.env.NODE_ENV === "production",
      httpOnly: true,
      maxAge: 30 * 24 * 60 * 60 * 1e3
      // 30 days
    }
  };
  app2.set("trust proxy", 1);
  app2.use(session2(sessionSettings));
  app2.use(passport.initialize());
  app2.use(passport.session());
  passport.use(
    new LocalStrategy({ usernameField: "email" }, async (email, password, done) => {
      try {
        const user = await storage.getUserByEmail(email);
        if (!user || !await comparePasswords(password, user.password)) {
          return done(null, false, { message: "Invalid email or password" });
        }
        if (!user.isActive) {
          return done(null, false, { message: "Account is disabled" });
        }
        return done(null, user);
      } catch (error) {
        return done(error);
      }
    })
  );
  passport.serializeUser((user, done) => done(null, user.id));
  passport.deserializeUser(async (id, done) => {
    try {
      const user = await storage.getUser(id);
      done(null, user);
    } catch (error) {
      done(error);
    }
  });
  app2.post("/api/register", async (req, res, next) => {
    try {
      const validatedData = insertUserSchema.parse(req.body);
      const existingUser = await storage.getUserByEmail(validatedData.email);
      if (existingUser) {
        return res.status(400).json({ message: "User with this email already exists" });
      }
      const existingUsername = await storage.getUserByUsername(validatedData.username);
      if (existingUsername) {
        return res.status(400).json({ message: "Username already taken" });
      }
      const user = await storage.createUser({
        ...validatedData,
        password: await hashPassword(validatedData.password)
      });
      req.login(user, (err) => {
        if (err) return next(err);
        res.status(201).json({
          id: user.id,
          username: user.username,
          email: user.email,
          firstName: user.firstName,
          lastName: user.lastName,
          role: user.role,
          preferredLanguage: user.preferredLanguage,
          isActive: user.isActive
        });
      });
    } catch (error) {
      if (error.name === "ZodError") {
        return res.status(400).json({
          message: "Validation failed",
          errors: error.errors
        });
      }
      next(error);
    }
  });
  app2.post("/api/login", (req, res, next) => {
    passport.authenticate("local", (err, user, info) => {
      if (err) return next(err);
      if (!user) {
        return res.status(401).json({
          message: info?.message || "Authentication failed"
        });
      }
      req.login(user, (err2) => {
        if (err2) return next(err2);
        res.status(200).json({
          id: user.id,
          username: user.username,
          email: user.email,
          firstName: user.firstName,
          lastName: user.lastName,
          role: user.role,
          preferredLanguage: user.preferredLanguage,
          isActive: user.isActive
        });
      });
    })(req, res, next);
  });
  app2.post("/api/logout", (req, res, next) => {
    req.logout((err) => {
      if (err) return next(err);
      res.sendStatus(200);
    });
  });
  app2.get("/api/user", (req, res) => {
    if (!req.isAuthenticated()) return res.sendStatus(401);
    const user = req.user;
    res.json({
      id: user.id,
      username: user.username,
      email: user.email,
      firstName: user.firstName,
      lastName: user.lastName,
      role: user.role,
      preferredLanguage: user.preferredLanguage,
      isActive: user.isActive
    });
  });
  app2.post("/api/forgot-password", async (req, res) => {
    try {
      const { email } = req.body;
      const user = await storage.getUserByEmail(email);
      if (!user) {
        return res.status(200).json({
          message: "If the email exists, password reset instructions have been sent"
        });
      }
      res.status(200).json({
        message: "Password reset instructions have been sent to your email"
      });
    } catch (error) {
      res.status(500).json({ message: "Internal server error" });
    }
  });
}

// server/routes.ts
function registerRoutes(app2) {
  setupAuth(app2);
  app2.post("/api/agri-planner/session", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionData = insertAgriPlannerSessionSchema.parse({
        ...req.body,
        userId: req.user.id
      });
      const session3 = await storage.createAgriPlannerSession(sessionData);
      res.status(201).json(session3);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.get("/api/agri-planner/sessions", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessions = await storage.getUserAgriPlannerSessions(req.user.id);
      res.json(sessions);
    } catch (error) {
      res.status(500).json({ error: error.message });
    }
  });
  app2.get("/api/agri-planner/session/:id", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.id);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(404).json({ error: "Session not found" });
      }
      res.json(session3);
    } catch (error) {
      res.status(500).json({ error: error.message });
    }
  });
  app2.patch("/api/agri-planner/session/:id", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.id);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(404).json({ error: "Session not found" });
      }
      const updates = insertAgriPlannerSessionSchema.partial().parse(req.body);
      const updatedSession = await storage.updateAgriPlannerSession(sessionId, updates);
      res.json(updatedSession);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.post("/api/agri-planner/land-details", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const landDetails2 = insertLandDetailsSchema.parse(req.body);
      const session3 = await storage.getAgriPlannerSession(landDetails2.sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const result = await storage.createLandDetails(landDetails2);
      res.status(201).json(result);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.get("/api/agri-planner/land-details/:sessionId", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.sessionId);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const landDetails2 = await storage.getLandDetailsBySession(sessionId);
      res.json(landDetails2);
    } catch (error) {
      res.status(500).json({ error: error.message });
    }
  });
  app2.patch("/api/agri-planner/land-details/:sessionId", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.sessionId);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const updates = insertLandDetailsSchema.partial().parse(req.body);
      const result = await storage.updateLandDetails(sessionId, updates);
      res.json(result);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.post("/api/agri-planner/crop-history", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const cropHistory2 = insertCropHistorySchema.parse(req.body);
      const session3 = await storage.getAgriPlannerSession(cropHistory2.sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const result = await storage.createCropHistory(cropHistory2);
      res.status(201).json(result);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.get("/api/agri-planner/crop-history/:sessionId", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.sessionId);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const cropHistory2 = await storage.getCropHistoryBySession(sessionId);
      res.json(cropHistory2);
    } catch (error) {
      res.status(500).json({ error: error.message });
    }
  });
  app2.delete("/api/agri-planner/crop-history/:id", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const cropId = parseInt(req.params.id);
      await storage.deleteCropHistory(cropId);
      res.status(204).send();
    } catch (error) {
      res.status(500).json({ error: error.message });
    }
  });
  app2.post("/api/agri-planner/irrigation-details", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const irrigationDetails2 = insertIrrigationDetailsSchema.parse(req.body);
      const session3 = await storage.getAgriPlannerSession(irrigationDetails2.sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const result = await storage.createIrrigationDetails(irrigationDetails2);
      res.status(201).json(result);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.get("/api/agri-planner/irrigation-details/:sessionId", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.sessionId);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const irrigationDetails2 = await storage.getIrrigationDetailsBySession(sessionId);
      res.json(irrigationDetails2);
    } catch (error) {
      res.status(500).json({ error: error.message });
    }
  });
  app2.patch("/api/agri-planner/irrigation-details/:sessionId", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.sessionId);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const updates = insertIrrigationDetailsSchema.partial().parse(req.body);
      const result = await storage.updateIrrigationDetails(sessionId, updates);
      res.json(result);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.post("/api/agri-planner/soil-report", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const soilReport = insertSoilReportsSchema.parse(req.body);
      const session3 = await storage.getAgriPlannerSession(soilReport.sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const result = await storage.createSoilReport(soilReport);
      res.status(201).json(result);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.get("/api/agri-planner/soil-report/:sessionId", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.sessionId);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const soilReport = await storage.getSoilReportBySession(sessionId);
      res.json(soilReport);
    } catch (error) {
      res.status(500).json({ error: error.message });
    }
  });
  app2.patch("/api/agri-planner/soil-report/:sessionId", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.sessionId);
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const updates = insertSoilReportsSchema.partial().parse(req.body);
      const result = await storage.updateSoilReport(sessionId, updates);
      res.json(result);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.post("/api/agri-planner/ai-insight", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const aiInsight = insertAiInsightsSchema.parse(req.body);
      const session3 = await storage.getAgriPlannerSession(aiInsight.sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const result = await storage.createAiInsight(aiInsight);
      res.status(201).json(result);
    } catch (error) {
      res.status(400).json({ error: error.message });
    }
  });
  app2.get("/api/agri-planner/ai-insights/:sessionId", async (req, res) => {
    if (!req.isAuthenticated()) {
      return res.status(401).json({ error: "Authentication required" });
    }
    try {
      const sessionId = parseInt(req.params.sessionId);
      const stepNumber = req.query.step ? parseInt(req.query.step) : void 0;
      const session3 = await storage.getAgriPlannerSession(sessionId);
      if (!session3 || session3.userId !== req.user.id) {
        return res.status(403).json({ error: "Access denied" });
      }
      const insights = stepNumber ? await storage.getAiInsightsByStep(sessionId, stepNumber) : await storage.getAiInsightsBySession(sessionId);
      res.json(insights);
    } catch (error) {
      res.status(500).json({ error: error.message });
    }
  });
  const httpServer = createServer(app2);
  return httpServer;
}

// server/vite.ts
import express from "express";
import fs from "fs";
import path2 from "path";
import { createServer as createViteServer, createLogger } from "vite";

// vite.config.ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";
import runtimeErrorOverlay from "@replit/vite-plugin-runtime-error-modal";
var vite_config_default = defineConfig({
  plugins: [
    react(),
    runtimeErrorOverlay(),
    ...process.env.NODE_ENV !== "production" && process.env.REPL_ID !== void 0 ? [
      await import("@replit/vite-plugin-cartographer").then(
        (m) => m.cartographer()
      )
    ] : []
  ],
  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname, "client", "src"),
      "@shared": path.resolve(import.meta.dirname, "shared"),
      "@assets": path.resolve(import.meta.dirname, "attached_assets")
    }
  },
  root: path.resolve(import.meta.dirname, "client"),
  build: {
    outDir: path.resolve(import.meta.dirname, "dist/public"),
    emptyOutDir: true
  },
  server: {
    fs: {
      strict: true,
      deny: ["**/.*"]
    }
  }
});

// server/vite.ts
import { nanoid } from "nanoid";
var viteLogger = createLogger();
function log(message, source = "express") {
  const formattedTime = (/* @__PURE__ */ new Date()).toLocaleTimeString("en-US", {
    hour: "numeric",
    minute: "2-digit",
    second: "2-digit",
    hour12: true
  });
  console.log(`${formattedTime} [${source}] ${message}`);
}
async function setupVite(app2, server) {
  const serverOptions = {
    middlewareMode: true,
    hmr: { server },
    allowedHosts: true
  };
  const vite = await createViteServer({
    ...vite_config_default,
    configFile: false,
    customLogger: {
      ...viteLogger,
      error: (msg, options) => {
        viteLogger.error(msg, options);
        process.exit(1);
      }
    },
    server: serverOptions,
    appType: "custom"
  });
  app2.use(vite.middlewares);
  app2.use("*", async (req, res, next) => {
    const url = req.originalUrl;
    try {
      const clientTemplate = path2.resolve(
        import.meta.dirname,
        "..",
        "client",
        "index.html"
      );
      let template = await fs.promises.readFile(clientTemplate, "utf-8");
      template = template.replace(
        `src="/src/main.tsx"`,
        `src="/src/main.tsx?v=${nanoid()}"`
      );
      const page = await vite.transformIndexHtml(url, template);
      res.status(200).set({ "Content-Type": "text/html" }).end(page);
    } catch (e) {
      vite.ssrFixStacktrace(e);
      next(e);
    }
  });
}
function serveStatic(app2) {
  const distPath = path2.resolve(import.meta.dirname, "public");
  if (!fs.existsSync(distPath)) {
    throw new Error(
      `Could not find the build directory: ${distPath}, make sure to build the client first`
    );
  }
  app2.use(express.static(distPath));
  app2.use("*", (_req, res) => {
    res.sendFile(path2.resolve(distPath, "index.html"));
  });
}

// server/index.ts
var app = express2();
app.use(express2.json());
app.use(express2.urlencoded({ extended: false }));
app.use((req, res, next) => {
  const start = Date.now();
  const path3 = req.path;
  let capturedJsonResponse = void 0;
  const originalResJson = res.json;
  res.json = function(bodyJson, ...args) {
    capturedJsonResponse = bodyJson;
    return originalResJson.apply(res, [bodyJson, ...args]);
  };
  res.on("finish", () => {
    const duration = Date.now() - start;
    if (path3.startsWith("/api")) {
      let logLine = `${req.method} ${path3} ${res.statusCode} in ${duration}ms`;
      if (capturedJsonResponse) {
        logLine += ` :: ${JSON.stringify(capturedJsonResponse)}`;
      }
      if (logLine.length > 80) {
        logLine = logLine.slice(0, 79) + "\u2026";
      }
      log(logLine);
    }
  });
  next();
});
(async () => {
  const server = await registerRoutes(app);
  app.use((err, _req, res, _next) => {
    const status = err.status || err.statusCode || 500;
    const message = err.message || "Internal Server Error";
    res.status(status).json({ message });
    throw err;
  });
  if (app.get("env") === "development") {
    await setupVite(app, server);
  } else {
    serveStatic(app);
  }
  const port = 5e3;
  server.listen({
    port,
    host: "0.0.0.0",
    reusePort: true
  }, () => {
    log(`serving on port ${port}`);
  });
})();
