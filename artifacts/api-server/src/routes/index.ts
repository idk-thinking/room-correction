import { Router, type IRouter } from "express";
import healthRouter from "./health";
import measurementRouter from "./measurement";

const router: IRouter = Router();

router.use(healthRouter);
router.use(measurementRouter);

export default router;
