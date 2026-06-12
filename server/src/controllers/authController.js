const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const User = require('../models/User');
const { jwtSecret, jwtExpiresIn } = require('../config/auth');

const authController = {
  async register(req, res, next) {
    try {
      const { username, password } = req.body;

      const count = await User.count();
      if (count >= 10) {
        return res.status(403).json({ error: 'Maximum 10 users registered.' });
      }

      const existing = await User.findByUsername(username);
      if (existing) {
        return res.status(409).json({ error: 'Username already taken.' });
      }

      const passwordHash = await bcrypt.hash(password, 10);
      const userId = await User.create(username, passwordHash);

      const token = jwt.sign({ id: userId, username }, jwtSecret, { expiresIn: jwtExpiresIn });

      res.status(201).json({ userId, username, token });
    } catch (err) {
      next(err);
    }
  },

  async login(req, res, next) {
    try {
      const { username, password } = req.body;

      const user = await User.findByUsername(username);
      if (!user) {
        return res.status(401).json({ error: 'Invalid username or password.' });
      }

      const match = await bcrypt.compare(password, user.password_hash);
      if (!match) {
        return res.status(401).json({ error: 'Invalid username or password.' });
      }

      const token = jwt.sign({ id: user.id, username: user.username }, jwtSecret, { expiresIn: jwtExpiresIn });

      res.json({ userId: user.id, username: user.username, token });
    } catch (err) {
      next(err);
    }
  },

  async getProfile(req, res, next) {
    try {
      const user = await User.findById(req.user.id);
      if (!user) {
        return res.status(404).json({ error: 'User not found.' });
      }
      res.json(user);
    } catch (err) {
      next(err);
    }
  }
};

module.exports = authController;
