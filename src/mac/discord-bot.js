const { Client, GatewayIntentBits, Partials } = require('discord.js');
const fs = require('fs').promises;
const path = require('path');
const { v4: uuidv4 } = require('uuid');
const os = require('os');
const config = require('../../config/config');
const logger = require('../utils/logger');

// PC routing configuration
const SHARED_WORKSPACE = path.join(os.homedir(), 'Shared-Workspace/claude-orchestration');
const PC_PENDING_DIR = path.join(SHARED_WORKSPACE, 'mac-to-pc/pending');

class DiscordBotService {
  constructor() {
    this.client = new Client({
      intents: [
        GatewayIntentBits.Guilds,
        GatewayIntentBits.GuildMessages,
        GatewayIntentBits.MessageContent,
        GatewayIntentBits.DirectMessages,
      ],
      partials: [Partials.Channel, Partials.Message],
    });

    this.setupEventHandlers();
  }

  isAuthorized(userId) {
    return config.discord.authorizedUsers.includes(userId);
  }

  setupEventHandlers() {
    this.client.once('ready', () => {
      logger.info(`Discord bot logged in as ${this.client.user.tag}`);
      this.sendStartupNotification();
    });

    this.client.on('messageCreate', async (message) => {
      if (message.author.bot) return;
      if (!this.isAuthorized(message.author.id)) {
        if (message.content.startsWith('!')) {
          message.reply('⛔ Unauthorized. Your user ID: ' + message.author.id);
        }
        return;
      }

      const content = message.content.trim();

      if (content.startsWith('!task pc ')) {
        await this.createPcTask(message, content.replace('!task pc ', '').trim());
      } else if (content.startsWith('!task mac ')) {
        await this.createTask(message, content.replace('!task mac ', '').trim());
      } else if (content.startsWith('!task ')) {
        await this.createTask(message, content.replace('!task ', '').trim());
      } else if (content === '!status') {
        await this.sendStatus(message);
      } else if (content === '!queue') {
        await this.sendQueue(message);
      } else if (content === '!history') {
        await this.sendHistory(message);
      } else if (content === '!help') {
        await this.sendHelp(message);
      } else if (content.startsWith('!')) {
        message.reply('Unknown command. Use `!help` for available commands.');
      } else if (message.channel.type === 1) {
        // DM channel
        message.reply(
          `📝 Creating task...\n\n"${content.substring(0, 100)}${content.length > 100 ? '...' : ''}"`
        );
        await this.createTask(message, content);
      }
    });
  }

  async sendStartupNotification() {
    try {
      for (const userId of config.discord.authorizedUsers) {
        const user = await this.client.users.fetch(userId);
        if (user) {
          await user.send('🟢 Claudette Autonomous System Online\n\nReady to receive tasks.');
        }
      }
    } catch (error) {
      logger.error('Discord startup notification error: ' + error.message);
    }
  }

  async sendHelp(message) {
    message.reply(
      `🤖 **Claudette Autonomous System**\n\n` +
        `**Commands:**\n` +
        `\`!task <description>\` - Run task on Mac (default)\n` +
        `\`!task mac <description>\` - Run task on Mac\n` +
        `\`!task pc <description>\` - Run task on Windows PC\n` +
        `\`!status\` - Check system status\n` +
        `\`!queue\` - View pending tasks\n` +
        `\`!history\` - Recent completed tasks\n` +
        `\`!help\` - Show this message\n\n` +
        `**Or DM me directly** with a task description.`
    );
  }

  async sendStatus(message) {
    try {
      const queueFiles = await fs.readdir(config.paths.tasksQueue).catch(() => []);
      const inProgressFiles = await fs.readdir(config.paths.tasksInProgress).catch(() => []);

      message.reply(
        `📊 **System Status**\n\n` +
          `🔄 Queue: ${queueFiles.filter((f) => f.endsWith('.md')).length}\n` +
          `⚙️ In Progress: ${inProgressFiles.filter((f) => f.endsWith('.md')).length}\n` +
          `✅ System: Online\n` +
          `🕐 ${new Date().toLocaleString()}`
      );
    } catch (error) {
      message.reply('❌ Error: ' + error.message);
    }
  }

  async sendQueue(message) {
    try {
      const files = await fs.readdir(config.paths.tasksQueue).catch(() => []);
      const mdFiles = files.filter((f) => f.endsWith('.md'));

      if (mdFiles.length === 0) {
        return message.reply('📭 Task queue is empty.');
      }

      let response = `📋 **Pending Tasks (${mdFiles.length}):**\n\n`;
      for (const file of mdFiles.slice(0, 10)) {
        const content = await fs.readFile(path.join(config.paths.tasksQueue, file), 'utf-8');
        const titleMatch = content.match(/## Task: (.+)/);
        response += `• ${titleMatch ? titleMatch[1] : file}\n`;
      }

      message.reply(response);
    } catch (error) {
      message.reply('❌ Error: ' + error.message);
    }
  }

  async sendHistory(message) {
    try {
      const files = await fs.readdir(config.paths.tasksDone).catch(() => []);
      const mdFiles = files.filter((f) => f.endsWith('.md'));

      if (mdFiles.length === 0) {
        return message.reply('📭 No completed tasks yet.');
      }

      let response = `✅ **Recent Completed:**\n\n`;
      for (const file of mdFiles.slice(-10).reverse()) {
        const content = await fs.readFile(path.join(config.paths.tasksDone, file), 'utf-8');
        const titleMatch = content.match(/## Task: (.+)/);
        response += `• ${titleMatch ? titleMatch[1] : file}\n`;
      }

      message.reply(response);
    } catch (error) {
      message.reply('❌ Error: ' + error.message);
    }
  }

  async createTask(message, description) {
    try {
      const taskId = uuidv4().substring(0, 8);
      const timestamp = new Date().toISOString();
      const filename = `${timestamp.split('T')[0]}-${taskId}.md`;

      const taskContent = `# Task ${taskId}
## Task: ${description.substring(0, 100)}

**Created:** ${timestamp}
**Source:** Discord
**User:** ${message.author.username}
**Status:** Queued

---

## Full Description

${description}

---

## Instructions for Claude Code

Execute this task completely. Use all available tools including:
- File system access
- Playwright for browser automation
- API calls
- Any MCP servers configured

When complete, write a summary of what was done.

---

## Execution Log

(To be filled by executor)

---

## Result

(To be filled by executor)
`;

      const taskPath = path.join(config.paths.tasksQueue, filename);
      await fs.writeFile(taskPath, taskContent);

      logger.info(`Discord task created: ${taskId} - ${description.substring(0, 50)}`);
      message.reply(
        `✅ **Task Created!**\n\n🆔 ID: \`${taskId}\`\n📋 Status: Queued\n🖥️ Target: Mac\n\nI'll notify you when it's complete.`
      );
    } catch (error) {
      logger.error('Discord task error: ' + error.message);
      message.reply('❌ Error: ' + error.message);
    }
  }

  async createPcTask(message, description) {
    try {
      const taskId = uuidv4().substring(0, 8);
      const timestamp = new Date().toISOString();
      const filename = `discord-task-${Date.now()}.md`;

      const taskContent = `# Discord Task for PC

**From:** Discord
**Time:** ${timestamp}
**Requested By:** ${message.author.username}
**Task ID:** ${taskId}

## Task
${description}

## Instructions
Execute with Claude Code. Full autonomy granted.
Send Telegram notification when complete with format:
"✅ PC completed: <summary of result>"
`;

      // Ensure PC pending directory exists
      await fs.mkdir(PC_PENDING_DIR, { recursive: true });

      const taskPath = path.join(PC_PENDING_DIR, filename);
      await fs.writeFile(taskPath, taskContent);

      logger.info(`Discord PC task created: ${taskId} - ${description.substring(0, 50)}`);
      message.reply(
        `✅ **PC Task Created!**\n\n🆔 ID: \`${taskId}\`\n📋 Status: Queued for PC\n🖥️ Target: Windows PC\n\nI'll notify you when it's complete.`
      );
    } catch (error) {
      logger.error('Discord PC task error: ' + error.message);
      message.reply('❌ Error creating PC task: ' + error.message);
    }
  }

  async sendNotification(message) {
    try {
      for (const userId of config.discord.authorizedUsers) {
        const user = await this.client.users.fetch(userId);
        if (user) await user.send(message);
      }
    } catch (error) {
      logger.error('Discord notification error: ' + error.message);
    }
  }

  async start() {
    logger.info('Launching Discord bot...');

    try {
      await this.client.login(config.discord.botToken);
      logger.info('Discord bot started');
    } catch (error) {
      logger.error('Discord bot login error: ' + error.message);
      throw error;
    }
  }

  async stop() {
    await this.client.destroy();
  }
}

module.exports = DiscordBotService;
